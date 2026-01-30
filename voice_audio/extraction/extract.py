from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from ..core import dsp
from ..core.wav_io import WavInfo, read_bytes_base64, read_wav_pcm16
from ..diarization.baseline import diarize_mfcc_kmeans
from ..diarization.pyannote import diarize_with_pyannote, result_to_feature_fields
from ..utils.feature_nesting import nest_feature_row_v2


@dataclass(frozen=True)
class ExtractConfig:
    frame_length_sec: float = 0.025
    hop_length_sec: float = 0.010
    n_fft: int = 512
    n_mels: int = 40
    n_mfcc: int = 13
    silence_db_threshold: float = -40.0
    include_audio_bytes_base64: bool = False
    include_trajectories: bool = False
    trajectory_hz: float = 10.0  # downsample trajectories to ~10 Hz
    include_optional_keys_with_null: bool = True
    include_diarization: bool = False
    diarization_max_speakers: int = 4
    diarization_num_speakers: int | None = None  # if set, force K
    diarization_min_segment_sec: float = 0.40
    include_diarization_trajectory: bool = False  # requires include_trajectories-like payload
    include_pyannote_diarization: bool = False  # ML, pre-trained
    pyannote_model_id: str = "pyannote/speaker-diarization-community-1"
    pyannote_use_auth_token_env: str = "HUGGINGFACE_TOKEN"  # token expected in env for gated models
    include_pyannote_diarization_trajectory: bool = False  # aligned to trajectory_hz
    include_audio_checksum: bool = True  # SHA-256 over input WAV bytes (streaming; moderate cost)
    output_format: str = "nested"  # "flat" | "nested" | "both"


def _stats(x: np.ndarray) -> dict[str, float]:
    x = x[np.isfinite(x)]
    if x.size == 0:
        return {"mean": float("nan"), "std": float("nan"), "min": float("nan"), "max": float("nan")}
    return {
        "mean": float(np.mean(x)),
        "std": float(np.std(x)),
        "min": float(np.min(x)),
        "max": float(np.max(x)),
    }


def _flatten_stats(prefix: str, x: np.ndarray) -> dict[str, float]:
    s = _stats(x)
    return {f"{prefix}_{k}": v for k, v in s.items()}


def _flatten_vector_stats(prefix: str, X: np.ndarray) -> dict[str, float]:
    """
    X: (n_frames, n_dim). Stats computed per-dimension.
    """
    out: dict[str, float] = {}
    if X.ndim != 2:
        return out
    for d in range(X.shape[1]):
        col = X[:, d]
        s = _stats(col)
        for k, v in s.items():
            out[f"{prefix}_{d+1}_{k}"] = v
    return out


def _contiguous_segments(mask: np.ndarray) -> list[tuple[int, int]]:
    """
    mask: boolean array length n (True = inside segment)
    returns list of [start,end) indices
    """
    if mask.size == 0:
        return []
    m = mask.astype(bool)
    diff = np.diff(m.astype(np.int8), prepend=0, append=0)
    starts = np.where(diff == 1)[0]
    ends = np.where(diff == -1)[0]
    return list(zip(starts.tolist(), ends.tolist()))


def _estimate_tempo_from_onsets(onset_env: np.ndarray, sr_hz: float) -> float:
    """
    Very rough tempo estimate from onset envelope autocorrelation.
    sr_hz here is onset_env sampling rate (frames/sec).
    """
    x = onset_env.astype(np.float32, copy=False)
    if x.size < 8:
        return float("nan")
    x = x - float(np.mean(x))
    if float(np.std(x)) < 1e-6:
        return float("nan")
    ac = np.correlate(x, x, mode="full")[x.size - 1 :]
    ac[0] = 0.0
    # search 40-240 BPM
    bpm_min, bpm_max = 40.0, 240.0
    lag_min = int(sr_hz * 60.0 / bpm_max)
    lag_max = int(sr_hz * 60.0 / bpm_min)
    lag_max = min(lag_max, ac.size - 1)
    if lag_max <= lag_min + 1:
        return float("nan")
    lag = int(np.argmax(ac[lag_min:lag_max])) + lag_min
    if lag <= 0:
        return float("nan")
    return float(60.0 * sr_hz / lag)


def _vibrato_from_pitch(f0: np.ndarray, frame_rate_hz: float) -> tuple[float, float]:
    """
    Estimate vibrato frequency/depth from pitch contour (non-ML heuristic).
    """
    x = f0[np.isfinite(f0)]
    if x.size < 16:
        return float("nan"), float("nan")
    # resample to ~10 Hz by simple decimation
    decim = max(1, int(round(frame_rate_hz / 10.0)))
    xs = f0.copy()
    # fill NaNs with mean of voiced
    mean_voiced = float(np.nanmean(xs))
    xs = np.where(np.isfinite(xs), xs, mean_voiced).astype(np.float32)
    xs = xs[::decim]
    fr = frame_rate_hz / decim
    xs = xs - float(np.mean(xs))
    if float(np.std(xs)) < 1e-6:
        return float("nan"), float("nan")
    spec = np.fft.rfft(xs)
    freqs = np.fft.rfftfreq(xs.size, d=1.0 / fr)
    mag = np.abs(spec).astype(np.float32)
    # search 3-10 Hz
    mask = (freqs >= 3.0) & (freqs <= 10.0)
    if not np.any(mask):
        return float("nan"), float("nan")
    idx = int(np.argmax(mag[mask]))
    sel_freqs = freqs[mask]
    sel_mag = mag[mask]
    vib_freq = float(sel_freqs[idx])
    vib_depth = float(sel_mag[idx] / max(1.0, xs.size))  # rough scale
    return vib_freq, vib_depth


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _segments_from_sample_mask(mask: np.ndarray) -> list[tuple[int, int]]:
    """
    mask: boolean array length n_samples (True = inside segment)
    returns list of [start,end) sample indices
    """
    if mask.size == 0:
        return []
    m = mask.astype(bool)
    diff = np.diff(m.astype(np.int8), prepend=0, append=0)
    starts = np.where(diff == 1)[0]
    ends = np.where(diff == -1)[0]
    return list(zip(starts.tolist(), ends.tolist()))


def _noise_type_heuristic(
    spectral_flatness_mean: float | None,
    spectral_slope_mean: float | None,
    spectral_centroid_hz_mean: float | None,
) -> str | None:
    """
    Very coarse, non-ML classification of background noise. This is NOT reliable; it exists only to populate doc-named fields.
    """
    if spectral_flatness_mean is None or spectral_slope_mean is None or spectral_centroid_hz_mean is None:
        return None
    if not (np.isfinite(spectral_flatness_mean) and np.isfinite(spectral_slope_mean) and np.isfinite(spectral_centroid_hz_mean)):
        return None

    flat = float(spectral_flatness_mean)
    slope = float(spectral_slope_mean)  # log(mag) / Hz (negative usually)
    cent = float(spectral_centroid_hz_mean)

    # tonal-ish vs noise-ish
    if flat < 0.08 and cent > 900.0:
        return "tonal_or_harmonic"

    # broadband-ish; attempt pink/brown-ish based on slope sign/magnitude
    # These thresholds are heuristic and tuned to telephony bandwidth (8kHz).
    if flat >= 0.20:
        if slope < -0.0012:
            return "brown_like_noise"
        if slope < -0.0006:
            return "pink_like_noise"
        return "white_like_noise"

    return "mixed_or_unknown"


def extract_non_ml_features(
    wav_path: str,
    cfg: ExtractConfig | None = None,
    extra_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    cfg = cfg or ExtractConfig()
    extra_metadata = extra_metadata or {}

    info, y = read_wav_pcm16(wav_path)
    sr = info.sample_rate

    frame_len = max(16, int(round(cfg.frame_length_sec * sr)))
    hop_len = max(8, int(round(cfg.hop_length_sec * sr)))
    frames = dsp.frame_signal(y, frame_len, hop_len)

    # Core header/meta
    out: dict[str, Any] = {
        "path": info.path,
        "sample_rate": info.sample_rate,
        "channels": info.channels,
        "bit_rate": info.bit_rate_bps,
        "duration_sec": info.duration_sec,
        "num_samples": int(y.size),
    }
    out.update(extra_metadata)
    # Doc-named core aliases/fields
    out["duration_seconds"] = float(info.duration_sec)
    out["start_time_seconds"] = 0.0
    out["end_time_seconds"] = float(info.duration_sec)
    out["bit_depth"] = int(info.sampwidth_bytes * 8)
    # audio_bytes is interpreted as raw PCM bytes (not base64 payload)
    out["audio_bytes"] = int(info.nframes * info.channels * info.sampwidth_bytes)
    if cfg.include_audio_checksum:
        out["audio_checksum"] = _sha256_file(wav_path)
    elif cfg.include_optional_keys_with_null:
        out["audio_checksum"] = None
    if cfg.include_audio_bytes_base64:
        out["audio_bytes_base64"] = read_bytes_base64(wav_path)
    elif cfg.include_optional_keys_with_null:
        out["audio_bytes_base64"] = None

    # Time-domain
    z = dsp.zcr(frames)
    r = dsp.rms(frames)
    e = dsp.energy(frames)
    out.update(_flatten_stats("zero_crossing_rate", z))
    out.update(_flatten_stats("rms", r))
    out.update(_flatten_stats("energy", e))

    # Extra time-domain distribution features (file-level)
    out["dc_offset_mean"] = float(np.mean(y)) if y.size else None
    out["abs_peak"] = float(np.max(np.abs(y))) if y.size else None
    out["peak_to_peak"] = float(np.max(y) - np.min(y)) if y.size else None
    out["clipping_ratio"] = float(np.mean(np.abs(y) >= 0.99)) if y.size else None
    out["amplitude_skewness"] = dsp.skewness(y) if y.size else None
    out["amplitude_kurtosis_excess"] = dsp.kurtosis_excess(y) if y.size else None
    out["amplitude_entropy"] = dsp.amplitude_entropy(y) if y.size else None
    # Crest factor (peak / RMS)
    out["crest_factor"] = float((out["abs_peak"] or 0.0) / (out["rms_mean"] + 1e-12)) if y.size else None
    # Dynamic range via percentiles
    if y.size:
        p95 = float(np.percentile(np.abs(y), 95))
        p05 = float(np.percentile(np.abs(y), 5))
        out["dynamic_range_p95_p05"] = p95 - p05
    else:
        out["dynamic_range_p95_p05"] = None

    # Silence / VAD heuristics
    max_r = float(np.max(r)) if r.size else 0.0
    max_r = max(max_r, 1e-8)
    r_db = 20.0 * np.log10(r / max_r + 1e-12)
    is_sil = r_db < cfg.silence_db_threshold
    silence_ratio = float(np.mean(is_sil)) if is_sil.size else float("nan")
    voice_activity_ratio = float(np.mean(~is_sil)) if is_sil.size else float("nan")
    out["silence_duration_ratio"] = silence_ratio
    out["voice_activity_ratio"] = voice_activity_ratio

    frame_rate = sr / float(hop_len)
    speaking_duration = float(np.sum(~is_sil) / frame_rate) if is_sil.size else float("nan")
    listening_duration = float(info.duration_sec - speaking_duration) if np.isfinite(speaking_duration) else float("nan")
    out["speaking_duration"] = speaking_duration
    out["listening_duration"] = listening_duration

    pauses = _contiguous_segments(is_sil)
    pause_durs = np.array([(end - start) / frame_rate for start, end in pauses], dtype=np.float32)
    out["pause_count"] = int(pause_durs.size)
    out["pause_frequency"] = float(pause_durs.size / max(info.duration_sec, 1e-6))
    out["pause_duration_mean"] = float(np.mean(pause_durs)) if pause_durs.size else float("nan")
    out["pause_duration_std"] = float(np.std(pause_durs)) if pause_durs.size else float("nan")
    out["pause_duration_max"] = float(np.max(pause_durs)) if pause_durs.size else float("nan")

    # Doc-named silence segment metrics / aliases
    out["num_silence_segments"] = out["pause_count"]
    out["silence_segment_avg_duration"] = out["pause_duration_mean"]
    out["silence_segment_std_duration"] = out["pause_duration_std"]
    out["longest_silence_duration"] = out["pause_duration_max"]
    out["silence_flag"] = bool(np.isfinite(out["silence_duration_ratio"]) and float(out["silence_duration_ratio"]) >= 0.80)

    # Speech (non-silence) segment stats
    speech_segs = _contiguous_segments(~is_sil)
    speech_durs = np.array([(end - start) / frame_rate for start, end in speech_segs], dtype=np.float32)
    out["speech_segment_count"] = int(speech_durs.size)
    out["speech_segment_duration_mean"] = float(np.mean(speech_durs)) if speech_durs.size else float("nan")
    out["speech_segment_duration_std"] = float(np.std(speech_durs)) if speech_durs.size else float("nan")
    out["speech_segment_duration_max"] = float(np.max(speech_durs)) if speech_durs.size else float("nan")

    # STFT + spectral
    st = dsp.stft_mag_power(y, sr=sr, n_fft=cfg.n_fft, hop_length=hop_len, win_length=frame_len)
    centroid = dsp.spectral_centroid(st.freqs_hz, st.mag)
    bandwidth = dsp.spectral_bandwidth(st.freqs_hz, st.mag, centroid)
    rolloff = dsp.spectral_rolloff(st.freqs_hz, st.power, roll_percent=0.85)
    flat = dsp.spectral_flatness(st.power)
    flux = dsp.spectral_flux(st.mag)
    sent = dsp.spectral_entropy(st.power)
    crest = dsp.spectral_crest(st.power)
    slope = dsp.spectral_slope(st.freqs_hz, st.mag)
    contrast = dsp.spectral_contrast(st.freqs_hz, st.mag, n_bands=6, fmin=100.0, fmax=min(3800.0, sr / 2.0))
    out.update(_flatten_stats("spectral_centroid_hz", centroid))
    out.update(_flatten_stats("spectral_bandwidth_hz", bandwidth))
    out.update(_flatten_stats("spectral_rolloff_hz", rolloff))
    out.update(_flatten_stats("spectral_flatness", flat))
    out.update(_flatten_stats("spectral_flux", flux))
    out.update(_flatten_stats("spectral_entropy", sent))
    out.update(_flatten_stats("spectral_crest", crest))
    out.update(_flatten_stats("spectral_slope", slope))
    out.update(_flatten_vector_stats("spectral_contrast", contrast))

    # Compatibility aliases (common schema names)
    out["spectral_centroid_mean"] = out["spectral_centroid_hz_mean"]
    out["spectral_centroid_std"] = out["spectral_centroid_hz_std"]
    out["spectral_rolloff_mean"] = out["spectral_rolloff_hz_mean"]
    out["spectral_rolloff_std"] = out["spectral_rolloff_hz_std"]
    out["bandwidth"] = out["spectral_bandwidth_hz_mean"]
    out["flux"] = out["spectral_flux_mean"]
    out["flatness"] = out["spectral_flatness_mean"]
    out["spectral_contrast_mean"] = [out.get(f"spectral_contrast_{i}_mean") for i in range(1, contrast.shape[1] + 1)] if contrast.size else []

    # Doc-named spectral aliases
    out["spectral_flatness"] = out.get("spectral_flatness_mean")
    out["spectral_flux"] = out.get("spectral_flux_mean")
    out["spectral_contrast"] = out.get("spectral_contrast_mean")
    out["freq_response_flatness"] = out.get("spectral_flatness_mean")

    # MFCC + mel
    mfcc, mel_db = dsp.mfcc(
        st.power,
        sr=sr,
        n_fft=cfg.n_fft,
        n_mels=cfg.n_mels,
        n_mfcc=cfg.n_mfcc,
        fmin=20.0,
        fmax=min(3800.0, sr / 2.0),
    )
    out.update(_flatten_vector_stats("mfcc", mfcc))
    d1 = dsp.delta(mfcc, width=9)
    d2 = dsp.delta(d1, width=9)
    out.update(_flatten_vector_stats("mfcc_delta", d1))
    out.update(_flatten_vector_stats("mfcc_delta2", d2))

    # MFCC list aliases
    out["mfcc_mean"] = [out.get(f"mfcc_{i}_mean") for i in range(1, cfg.n_mfcc + 1)]
    out["mfcc_std"] = [out.get(f"mfcc_{i}_std") for i in range(1, cfg.n_mfcc + 1)]

    # Doc-named MFCC scalar aliases (mfcc_1..mfcc_13 => mean)
    for i in range(1, cfg.n_mfcc + 1):
        out[f"mfcc_{i}"] = out.get(f"mfcc_{i}_mean")

    # Mel-band summary (8 bands) as requested; use first 8 mel bins of mel_db
    mel8 = mel_db[:, :8] if mel_db.shape[1] >= 8 else mel_db
    for i in range(mel8.shape[1]):
        out.update(_flatten_stats(f"mel_band_{i+1}_db", mel8[:, i]))
    out.update(_flatten_stats("mel_spectrogram_db", np.mean(mel_db, axis=1) if mel_db.size else np.array([], dtype=np.float32)))

    # Diarization (lightweight, optional)
    if cfg.include_diarization:
        hop_sec = hop_len / float(sr)
        # speech_mask: non-silence frames (simple VAD). Optionally tighten with voiced_prob.
        speech_mask = (~is_sil).astype(bool)
        diar = diarize_mfcc_kmeans(
            mfcc=mfcc,
            speech_mask=speech_mask,
            hop_sec=hop_sec,
            duration_sec=float(info.duration_sec),
            max_speakers=int(cfg.diarization_max_speakers),
            num_speakers=int(cfg.diarization_num_speakers) if cfg.diarization_num_speakers is not None else None,
            min_segment_sec=float(cfg.diarization_min_segment_sec),
            seed=0,
        )
        out["diarization_enabled"] = True
        out["diarization_num_speakers_est"] = int(diar.num_speakers)
        out["diarization_speaker_ids"] = diar.speaker_ids
        out["diarization_speaker_durations_sec"] = diar.speaker_durations_sec
        out["diarization_speaker_time_ratio"] = diar.speaker_time_ratio
        out["diarization_segments"] = [
            {
                "speaker_id": s.speaker_id,
                "start_sec": s.start_sec,
                "end_sec": s.end_sec,
                "duration_sec": s.duration_sec,
            }
            for s in diar.segments
        ]

        # Optional diarization trajectory aligned to trajectory step (integer speaker index, None for non-speech)
        if cfg.include_diarization_trajectory:
            step = max(1, int(round(frame_rate / max(cfg.trajectory_hz, 1e-6))))
            lab = diar.frame_labels[::step].astype(np.int32)
            out["diarization_speaker_trajectory"] = [int(x) if int(x) >= 0 else None for x in lab.tolist()]
        elif cfg.include_optional_keys_with_null:
            out["diarization_speaker_trajectory"] = None
    else:
        out["diarization_enabled"] = False
        if cfg.include_optional_keys_with_null:
            out["diarization_num_speakers_est"] = None
            out["diarization_speaker_ids"] = None
            out["diarization_speaker_durations_sec"] = None
            out["diarization_speaker_time_ratio"] = None
            out["diarization_segments"] = None
            out["diarization_speaker_trajectory"] = None

    # Pyannote diarization (ML, optional)
    if cfg.include_pyannote_diarization:
        import os

        token = os.environ.get(str(cfg.pyannote_use_auth_token_env)) or None
        res = diarize_with_pyannote(
            wav_path=str(wav_path),
            model_id=str(cfg.pyannote_model_id),
            auth_token=token,
            duration_sec=float(info.duration_sec),
        )
        out.update(
            result_to_feature_fields(
                res,
                include_trajectory=bool(cfg.include_pyannote_diarization_trajectory),
                trajectory_hz=float(cfg.trajectory_hz),
                duration_sec=float(info.duration_sec),
            )
        )
    else:
        out["pyannote_diarization_enabled"] = False
        if cfg.include_optional_keys_with_null:
            out["pyannote_diarization_model_id"] = None
            out["pyannote_diarization_speaker_ids"] = None
            out["pyannote_diarization_speaker_durations_sec"] = None
            out["pyannote_diarization_speaker_time_ratio"] = None
            out["pyannote_diarization_segments"] = None
            out["pyannote_diarization_speaker_trajectory"] = None

    # Pitch / voice quality heuristics
    f0, voiced_prob = dsp.pitch_autocorr(frames, sr=sr, fmin=50.0, fmax=400.0)
    out.update(_flatten_stats("pitch_hz", f0))
    out["pitch_instability"] = out.get("pitch_hz_std")
    out.update(_flatten_stats("voiced_prob", voiced_prob))

    # Compatibility aliases for pitch naming
    out["pitch_mean"] = out.get("pitch_hz_mean")
    out["pitch_std"] = out.get("pitch_hz_std")
    out["fundamental_frequency_mean"] = out.get("pitch_hz_mean")
    out["fundamental_frequency_std"] = out.get("pitch_hz_std")
    # Single scalar alias requested (use mean)
    out["fundamental_frequency"] = out.get("pitch_hz_mean")

    # Vibrato
    vib_f, vib_d = _vibrato_from_pitch(f0, frame_rate_hz=frame_rate)
    out["vibrato_frequency_hz"] = vib_f
    out["vibrato_depth_hz"] = vib_d
    out["pitch_vibrato_freq"] = vib_f
    out["vibrato_frequency"] = vib_f
    out["vibrato_depth"] = vib_d

    # HNR/NHR
    hnr = dsp.hnr_from_pitch(frames, sr=sr, f0_hz=f0)
    out.update(_flatten_stats("hnr_db", hnr))
    # Doc-named alias (use mean)
    out["harmonic_to_noise_ratio_mean_db"] = out.get("hnr_db_mean")
    # NHR derived (rough): nhr ~= 10^(-HNR/10)
    if np.isfinite(out.get("hnr_db_mean", float("nan"))):
        out["nhr"] = float(10.0 ** (-out["hnr_db_mean"] / 10.0))
    else:
        out["nhr"] = float("nan")

    # Jitter/Shimmer (very rough, non-ML heuristic)
    periods = np.where(np.isfinite(f0) & (f0 > 0), sr / f0, np.nan).astype(np.float32)
    p = periods[np.isfinite(periods)]
    if p.size >= 3:
        jitter = float(np.mean(np.abs(np.diff(p))) / (float(np.mean(p)) + 1e-9))
    else:
        jitter = float("nan")
    # shimmer proxy using RMS per voiced frame
    rv = r[np.isfinite(f0)]
    if rv.size >= 3:
        shimmer = float(np.mean(np.abs(np.diff(rv))) / (float(np.mean(rv)) + 1e-9))
    else:
        shimmer = float("nan")
    out["jitter_local"] = jitter
    out["shimmer_local"] = shimmer
    out["jitter"] = jitter
    out["shimmer"] = shimmer

    # Doc-named jitter/shimmer fields and contributions (heuristic)
    out["jitter_mean_percent"] = float(jitter * 100.0) if np.isfinite(jitter) else float("nan")
    out["voice_jitter_percent"] = out["jitter_mean_percent"]
    out["shimmer_mean_percent"] = float(shimmer * 100.0) if np.isfinite(shimmer) else float("nan")
    out["voice_shimmer_percent"] = out["shimmer_mean_percent"]
    den_js = (jitter if np.isfinite(jitter) else 0.0) + (shimmer if np.isfinite(shimmer) else 0.0) + 1e-12
    out["jitter_contribution"] = float(jitter / den_js) if np.isfinite(jitter) else None
    out["shimmer_contribution"] = float(shimmer / den_js) if np.isfinite(shimmer) else None

    # Derived voice quality heuristic scores (0..1, interpretable but non-ML)
    # These are intentionally simple; tweak thresholds to your domain.
    def _norm01(x: float, lo: float, hi: float) -> float:
        if not np.isfinite(x):
            return float("nan")
        return float(min(1.0, max(0.0, (x - lo) / (hi - lo + 1e-12))))

    out["voice_quality_roughness"] = _norm01(jitter + shimmer, 0.00, 0.08)
    out["voice_quality_breathiness"] = _norm01(out["nhr"], 0.05, 0.35)
    out["voice_quality_strain"] = _norm01(float(np.nanmean(r_db)) if r_db.size else float("nan"), -35.0, -10.0)
    out["voice_strain"] = out["voice_quality_strain"]

    # Rhythm regularity from energy peak intervals (syllable proxy)
    env = r.copy()
    if env.size >= 5:
        thr = float(np.mean(env) + 1.0 * np.std(env))
        peaks = np.where((env[1:-1] > env[:-2]) & (env[1:-1] > env[2:]) & (env[1:-1] > thr))[0] + 1
        if peaks.size >= 3:
            ipi = np.diff(peaks) / frame_rate
            cv = float(np.std(ipi) / (float(np.mean(ipi)) + 1e-9))
            out["speech_rhythm_regularity"] = float(1.0 / (1.0 + cv))
            out["speech_regularity_score"] = out["speech_rhythm_regularity"]
            # approximate syllable -> word rate
            syll_per_sec = float(peaks.size / max(info.duration_sec, 1e-6))
            est_wpm = (syll_per_sec / 1.4) * 60.0
            out["speech_rate_wpm_est"] = est_wpm
        else:
            out["speech_rhythm_regularity"] = float("nan")
            out["speech_regularity_score"] = float("nan")
            out["speech_rate_wpm_est"] = float("nan")
    else:
        out["speech_rhythm_regularity"] = float("nan")
        out["speech_regularity_score"] = float("nan")
        out["speech_rate_wpm_est"] = float("nan")

    # Onsets + tempo from spectral flux
    onset_env = flux.astype(np.float32)
    if onset_env.size >= 5:
        thr = float(np.mean(onset_env) + 1.5 * np.std(onset_env))
        onsets = np.where((onset_env[1:-1] > onset_env[:-2]) & (onset_env[1:-1] > onset_env[2:]) & (onset_env[1:-1] > thr))[0] + 1
        out["onset_count"] = int(onsets.size)
        out["tempo_bpm_est"] = _estimate_tempo_from_onsets(onset_env, sr_hz=frame_rate)
    else:
        out["onset_count"] = 0
        out["tempo_bpm_est"] = float("nan")
    out["tempo"] = out["tempo_bpm_est"]

    # SNR estimate from voiced/non-voiced frames
    if r.size:
        noise_rms = float(np.median(r[is_sil])) if np.any(is_sil) else float(np.percentile(r, 10))
        speech_rms = float(np.median(r[~is_sil])) if np.any(~is_sil) else float(np.percentile(r, 90))
        out["snr_db_est"] = float(20.0 * np.log10((speech_rms + 1e-9) / (noise_rms + 1e-9)))
    else:
        out["snr_db_est"] = float("nan")

    # Doc-named noise/SNR fields
    out["average_audio_snr_db"] = out.get("snr_db_est")
    if r.size:
        out["background_noise_intensity"] = float(noise_rms)
        out["noise_intensity"] = float(noise_rms)
        out["noise_floor_db"] = float(20.0 * np.log10((noise_rms + 1e-12) / (max_r + 1e-12)))
    else:
        out["background_noise_intensity"] = None
        out["noise_intensity"] = None
        out["noise_floor_db"] = None

    # energy-based noise proxy from silent frames
    if e.size and np.any(is_sil):
        out["background_noise_energy"] = float(np.median(e[is_sil]))
    elif e.size:
        out["background_noise_energy"] = float(np.percentile(e, 10))
    else:
        out["background_noise_energy"] = None

    # Formants (non-ML LPC; approximate)
    formants = dsp.formants_lpc(frames[np.isfinite(f0)], sr=sr, stride=3) if frames.size else np.array([np.nan, np.nan, np.nan], dtype=np.float32)
    out["formant_frequencies_hz"] = [float(x) if np.isfinite(x) else None for x in formants]
    out["formant_frequencies"] = out["formant_frequencies_hz"]

    # Echo + environment heuristics
    es = dsp.echo_score(y, sr=sr)
    out["echo_score"] = float(es)
    out["echo_detected"] = bool(es >= 0.12)

    # Background heuristics (rule-based, non-ML; intentionally coarse)
    # Band energies
    freqs = st.freqs_hz
    P = st.power
    if P.size:
        def band_power(f_lo: float, f_hi: float) -> np.ndarray:
            m = (freqs >= f_lo) & (freqs <= f_hi)
            if not np.any(m):
                return np.zeros((P.shape[0],), dtype=np.float32)
            return np.sum(P[:, m], axis=1).astype(np.float32)

        total_pow = np.sum(P, axis=1) + 1e-12
        siren_band = band_power(600.0, 1600.0) / total_pow
        low_band = band_power(80.0, 300.0) / total_pow
        music_band = band_power(200.0, 3000.0) / total_pow

        # siren: strong mid band + modulation 0.5-5Hz
        sb = siren_band - float(np.mean(siren_band))
        mod = np.abs(np.fft.rfft(sb))
        mod_f = np.fft.rfftfreq(sb.size, d=1.0 / frame_rate)
        mod_mask = (mod_f >= 0.5) & (mod_f <= 5.0)
        siren_mod_peak = float(np.max(mod[mod_mask])) if np.any(mod_mask) else 0.0
        siren_score = float(np.mean(siren_band)) * (siren_mod_peak / (float(np.max(mod)) + 1e-9))

        siren_detected = bool(siren_score > 0.06)
        traffic_detected = bool(float(np.mean(flat)) > 0.25 and float(np.mean(centroid)) < 900.0 and float(np.mean(low_band)) > 0.20)
        music_detected = bool(not siren_detected and float(np.mean(music_band)) > 0.55 and (np.isfinite(out["tempo_bpm_est"]) and out["tempo_bpm_est"] > 50))
        tv_radio_detected = bool(music_detected and float(np.mean(flat)) < 0.20)
        indoor_detected = bool(out["echo_detected"] and not traffic_detected)

        out["siren_detected"] = siren_detected
        out["traffic_detected"] = traffic_detected
        out["music_detected"] = music_detected
        out["tv_radio_detected"] = tv_radio_detected
        out["indoor_detected"] = indoor_detected

        if siren_detected:
            out["background_sound_id"] = "SIREN"
        elif music_detected:
            out["background_sound_id"] = "MUSIC"
        elif traffic_detected:
            out["background_sound_id"] = "TRAFFIC_NOISE"
        elif silence_ratio > 0.8:
            out["background_sound_id"] = "QUIET"
        else:
            out["background_sound_id"] = "UNSPECIFIED"
    else:
        out["siren_detected"] = False
        out["traffic_detected"] = False
        out["music_detected"] = False
        out["tv_radio_detected"] = False
        out["indoor_detected"] = False
        out["background_sound_id"] = "UNSPECIFIED"

    # Optional trajectories (large)
    if cfg.include_trajectories:
        step = max(1, int(round(frame_rate / max(cfg.trajectory_hz, 1e-6))))
        pitch_traj = f0[::step].astype(np.float32)
        rms_traj = r[::step].astype(np.float32)
        out["pitch_contour_trajectory"] = [float(x) if np.isfinite(x) else None for x in pitch_traj]
        out["energy_contour_trajectory"] = [float(x) if np.isfinite(x) else None for x in rms_traj]
    elif cfg.include_optional_keys_with_null:
        out["pitch_contour_trajectory"] = None
        out["energy_contour_trajectory"] = None

    # Back-compat alias keys requested in the prompt
    out["hnr"] = out.get("hnr_db_mean")
    out["speech_rate_wpm"] = out.get("speech_rate_wpm_est")
    out["speech_rate"] = out.get("speech_rate_wpm_est")

    # Doc-named speech/prosody fields
    out["articulation_rate_wpm"] = out.get("speech_rate_wpm_est")
    if np.isfinite(out.get("speaking_duration", float("nan"))) and np.isfinite(out.get("listening_duration", float("nan"))):
        out["speech_to_silence_ratio"] = float(out["speaking_duration"] / max(out["listening_duration"], 1e-9))
    else:
        out["speech_to_silence_ratio"] = None

    # Doc-named pitch fields and derived stats
    out["f0_hz"] = out.get("pitch_hz_mean")
    out["pitch_hz"] = out.get("pitch_hz_mean")
    out["pitch_range_hz"] = (
        float(out["pitch_hz_max"] - out["pitch_hz_min"])
        if np.isfinite(out.get("pitch_hz_max", float("nan"))) and np.isfinite(out.get("pitch_hz_min", float("nan")))
        else None
    )
    if np.isfinite(out.get("pitch_hz_mean", float("nan"))) and np.isfinite(out.get("pitch_hz_std", float("nan"))):
        out["pitch_variance_contribution"] = float(out["pitch_hz_std"] / max(out["pitch_hz_mean"], 1e-9))
    else:
        out["pitch_variance_contribution"] = None

    # f0 vibrato doc-named aliases
    out["f0_vibrato_rate"] = out.get("vibrato_frequency_hz")
    out["f0_vibrato_extent"] = out.get("vibrato_depth_hz")

    # pitch slope in Hz/sec (voiced frames only)
    t = (np.arange(f0.size, dtype=np.float32) * (hop_len / float(sr))) if f0.size else np.zeros((0,), dtype=np.float32)
    voiced = np.isfinite(f0) & (f0 > 0)
    if np.sum(voiced) >= 5:
        tt = t[voiced].astype(np.float64)
        yy = f0[voiced].astype(np.float64)
        tt = tt - float(np.mean(tt))
        yy = yy - float(np.mean(yy))
        denom = float(np.sum(tt * tt)) + 1e-12
        out["pitch_slope_hz_per_sec"] = float(np.sum(tt * yy) / denom)
    else:
        out["pitch_slope_hz_per_sec"] = None

    # pitch_contour_type (heuristic label)
    pitch_cv = out["pitch_variance_contribution"] if isinstance(out.get("pitch_variance_contribution"), (int, float)) else None
    sat_ratio = float(np.mean(voiced & (f0 >= 399.0))) if f0.size else 0.0
    if sat_ratio > 0.20:
        out["pitch_contour_type"] = "saturated_or_mixed"
    elif pitch_cv is None:
        out["pitch_contour_type"] = None
    elif pitch_cv < 0.15:
        out["pitch_contour_type"] = "stable"
    elif pitch_cv > 0.35:
        out["pitch_contour_type"] = "unstable"
    else:
        out["pitch_contour_type"] = "mixed"

    # Energy dynamic range in dB and normalized energy
    if e.size:
        p95e = float(np.percentile(e, 95))
        p05e = float(np.percentile(e, 5))
        out["energy_dynamic_range_db"] = float(10.0 * np.log10((p95e + 1e-12) / (p05e + 1e-12)))
        out["energy_normalized"] = float(out["energy_mean"] / (out["energy_max"] + 1e-12)) if np.isfinite(out.get("energy_mean", float("nan"))) else None
    else:
        out["energy_dynamic_range_db"] = None
        out["energy_normalized"] = None

    # temporal centroid (sec) from frame energies
    if e.size:
        te = (np.arange(e.size, dtype=np.float32) * (hop_len / float(sr))).astype(np.float32)
        w = np.maximum(e.astype(np.float32), 0.0)
        denom = float(np.sum(w)) + 1e-12
        out["temporal_centroid"] = float(np.sum(te * w) / denom)
    else:
        out["temporal_centroid"] = None

    # frames_processed
    out["frames_processed"] = int(frames.shape[0])

    # speech_rate_increase_contribution (coarse proxy from early vs late thirds)
    if r.size >= 9:
        env2 = r.astype(np.float32)
        thr2 = float(np.mean(env2) + 1.0 * np.std(env2)) if env2.size else float("inf")
        peaks2 = np.where((env2[1:-1] > env2[:-2]) & (env2[1:-1] > env2[2:]) & (env2[1:-1] > thr2))[0] + 1
        n = int(r.size)
        a0, a1 = 0, n // 3
        b0, b1 = (2 * n) // 3, n
        p_a = int(np.sum((peaks2 >= a0) & (peaks2 < a1)))
        p_b = int(np.sum((peaks2 >= b0) & (peaks2 < b1)))
        dur_a = float((a1 - a0) / frame_rate)
        dur_b = float((b1 - b0) / frame_rate)
        syll_a = (p_a / max(dur_a, 1e-9))
        syll_b = (p_b / max(dur_b, 1e-9))
        wpm_a = (syll_a / 1.4) * 60.0
        wpm_b = (syll_b / 1.4) * 60.0
        out["speech_rate_increase_contribution"] = float((wpm_b - wpm_a) / max(wpm_a, 1e-6))
    else:
        out["speech_rate_increase_contribution"] = None

    # rms_loudness_sone (relative-to-dBFS estimate; not physical SPL-calibrated loudness)
    if np.isfinite(out.get("rms_mean", float("nan"))):
        rms_dbfs = float(20.0 * np.log10(float(out["rms_mean"]) + 1e-12))
        # Convention here: -20 dBFS ~= 1 "relative sone", each +10 dB doubles.
        out["rms_loudness_sone"] = float(2.0 ** ((rms_dbfs + 20.0) / 10.0))
    else:
        out["rms_loudness_sone"] = None

    # dropout_frames / dropout_frames_count (digital zero-run segments)
    # We define dropouts as >=20ms contiguous runs of (near) exact zeros.
    if y.size:
        zero_mask = np.abs(y) <= 1e-9
        segs = _segments_from_sample_mask(zero_mask)
        min_len = int(round(0.020 * sr))
        keep = [(s, ee) for (s, ee) in segs if (ee - s) >= min_len]
        out["dropout_frames_count"] = int(len(keep))
        out["dropout_frames"] = [
            {"start_sec": float(s / sr), "end_sec": float(ee / sr), "duration_sec": float((ee - s) / sr)} for (s, ee) in keep
        ]
    else:
        out["dropout_frames_count"] = 0
        out["dropout_frames"] = []

    # noise_type / background_noise_type (heuristic)
    nt = _noise_type_heuristic(out.get("spectral_flatness_mean"), out.get("spectral_slope_mean"), out.get("spectral_centroid_hz_mean"))
    out["noise_type"] = nt
    out["background_noise_type"] = nt

    # Energy volatility (requested): std/mean over frame energies
    em = out.get("energy_mean")
    es = out.get("energy_std")
    if isinstance(em, (int, float)) and isinstance(es, (int, float)) and np.isfinite(em) and np.isfinite(es):
        out["energy_volatility"] = float(es / (em + 1e-12))
    else:
        out["energy_volatility"] = None

    fmt = str(cfg.output_format or "nested").lower().strip()
    if fmt == "flat":
        return out
    nested = nest_feature_row_v2(out)
    if fmt == "both":
        nested["_flat"] = out
    return nested


def dumps_json(obj: dict[str, Any]) -> str:
    """
    JSON serializer that safely handles NaN/Inf by converting them to null.
    """
    def _clean(v: Any) -> Any:
        if isinstance(v, float) and (not np.isfinite(v)):
            return None
        if isinstance(v, dict):
            return {k: _clean(vv) for k, vv in v.items()}
        if isinstance(v, list):
            return [_clean(x) for x in v]
        return v

    return json.dumps(_clean(obj), ensure_ascii=False, sort_keys=True)


