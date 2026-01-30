from __future__ import annotations

import re
from typing import Any

# NOTE: This module provides a lightweight, dependency-free schema transformation layer.
# It is intentionally conservative (no heavy recursion, no regex backtracking bombs).

_STAT_KEYS = ("mean", "std", "min", "max")
_STAT_SUFFIX_RE = re.compile(r"^(?P<base>.+)_(?P<stat>mean|std|min|max)$")
_MFCC_RE = re.compile(r"^(?P<kind>mfcc|mfcc_delta|mfcc_delta2)_(?P<i>\d{1,2})_(?P<stat>mean|std|min|max)$")
_MFCC_SCALAR_RE = re.compile(r"^mfcc_(?P<i>\d{1,2})$")
_MEL_BAND_RE = re.compile(r"^mel_band_(?P<i>\d{1,2})_db_(?P<stat>mean|std|min|max)$")
_SPECTRAL_CONTRAST_RE = re.compile(r"^spectral_contrast_(?P<i>\d{1,2})_(?P<stat>mean|std|min|max)$")


def _ensure_dict(root: dict[str, Any], *path: str) -> dict[str, Any]:
    cur: dict[str, Any] = root
    for p in path:
        nxt = cur.get(p)
        if not isinstance(nxt, dict):
            nxt = {}
            cur[p] = nxt
        cur = nxt
    return cur


def _maybe_add_stats(d: dict[str, Any], stat: str, v: Any) -> None:
    if stat in _STAT_KEYS:
        d[stat] = v


def nest_feature_row_v2(flat_row: dict[str, Any]) -> dict[str, Any]:
    """
    Convert the repo's legacy flat key/value feature row into a nested v2 structure.

    Output shape is designed to be human-friendly:
      - families are grouped (mfcc/mel/spectral/pitch/etc.)
      - stats are grouped under {mean,std,min,max}

    This does NOT attempt to be a lossless bidirectional mapping for every possible key naming
    in the world, but it *is* lossless for keys we explicitly recognize and for all unrecognized
    keys (they are preserved under `misc`).
    """
    out: dict[str, Any] = {"schema_version": 2}

    # Meta: keep common identity/header fields at top-level under meta.
    meta_keys = {
        "path",
        "sample_rate",
        "channels",
        "bit_rate",
        "duration_sec",
        "duration_seconds",
        "start_time_seconds",
        "end_time_seconds",
        "num_samples",
        "bit_depth",
        "audio_bytes",
        "audio_bytes_base64",
        "audio_checksum",
        "psap_location",
    }
    meta = {}
    for k in list(flat_row.keys()):
        if k in meta_keys:
            meta[k] = flat_row[k]
    if meta:
        out["meta"] = meta

    # Trajectories: large arrays should be grouped.
    traj_keys = {
        "pitch_contour_trajectory",
        "energy_contour_trajectory",
        "diarization_speaker_trajectory",
        "pyannote_diarization_speaker_trajectory",
    }
    traj = {}
    for k in traj_keys:
        if k in flat_row:
            traj[k] = flat_row[k]
    if traj:
        out["trajectories"] = traj

    # Known family buckets.
    out["time_domain"] = {}
    out["segmentation"] = {}
    out["spectral"] = {}
    out["mel"] = {"bands_db": {}}
    out["mfcc"] = {"coeff": {}, "delta": {}, "delta2": {}}
    out["pitch"] = {}
    out["voice_quality"] = {}
    out["environment"] = {}
    out["background"] = {}
    out["diarization"] = {}
    out["quality"] = {}
    misc: dict[str, Any] = {}

    # Helpers to assign common groups
    def put_stats(group: dict[str, Any], name: str, stat: str, val: Any) -> None:
        d = group.get(name)
        if not isinstance(d, dict):
            d = {}
            group[name] = d
        _maybe_add_stats(d, stat, val)

    for k, v in flat_row.items():
        if k in meta_keys or k in traj_keys:
            continue

        # Voice-quality aliases / duplicates: keep one canonical representation in v2.
        # We prefer:
        # - formant_frequencies_hz (list)
        # - hnr_db.stats.* (from hnr_db_* stats keys)
        # - jitter_local / shimmer_local (unitless ratios) + jitter_mean_percent / shimmer_mean_percent
        # - voice_quality_strain (proxy)
        if k == "formant_frequencies":
            # If only the non-_hz variant exists, keep it but normalize to *_hz.
            if "formant_frequencies_hz" not in flat_row:
                out["voice_quality"]["formant_frequencies_hz"] = v
            continue
        if k in {"hnr", "harmonic_to_noise_ratio_mean_db"}:
            # Redundant with hnr_db_* stats (preferred). Keep only if stats are missing.
            if not any(x in flat_row for x in ("hnr_db_mean", "hnr_db_std", "hnr_db_min", "hnr_db_max")):
                out["voice_quality"][k] = v
            continue
        if k in {"jitter", "shimmer"}:
            # Redundant with jitter_local/shimmer_local.
            if f"{k}_local" not in flat_row:
                out["voice_quality"][f"{k}_local"] = v
            continue
        if k in {"voice_jitter_percent", "voice_shimmer_percent", "voice_strain"}:
            # Redundant aliases.
            continue

        # Move common waveform/energy summary scalars into time_domain / segmentation buckets
        # so `misc` stays as a true "unknown/unclassified" fallback.
        if k in {
            "abs_peak",
            "peak_to_peak",
            "clipping_ratio",
            "crest_factor",
            "dynamic_range_p95_p05",
            "amplitude_entropy",
            "amplitude_kurtosis_excess",
            "amplitude_skewness",
            "energy_dynamic_range_db",
            "energy_normalized",
            "energy_volatility",
            "temporal_centroid",
        }:
            out["time_domain"][k] = v
            continue

        if k in {"speech_regularity_score", "speech_rhythm_regularity"}:
            out["segmentation"][k] = v
            continue

        # Redundant pitch aliases from legacy outputs. We keep canonical pitch fields under `pitch`
        # and avoid storing duplicates under `misc`.
        if k == "fundamental_frequency":
            # Prefer `pitch.f0_hz` / `pitch.pitch_hz` (already present in the flat row).
            continue

        # Legacy extractor includes a top-level `stats` dict with summaries.
        # `stats["mfcc"]` duplicates information already represented under `mfcc.coeff.*.{mean,std,min,max}` in v2,
        # so we drop only that part to avoid "MFCC in multiple places" in the nested schema.
        if k == "stats" and isinstance(v, dict):
            v2 = dict(v)
            v2.pop("mfcc", None)
            # These are now routed into their dedicated buckets, so avoid duplicating them here.
            v2.pop("pitch", None)
            v2.pop("fundamental_frequency", None)
            v2.pop("pause_duration", None)
            v2.pop("speech_segment_duration", None)
            v2.pop("dc_offset", None)
            if v2:
                misc["stats"] = v2
            continue

        # MFCC families
        m = _MFCC_RE.match(k)
        if m:
            kind = m.group("kind")
            i = str(int(m.group("i")))
            stat = m.group("stat")
            if kind == "mfcc":
                put_stats(out["mfcc"]["coeff"], i, stat, v)
            elif kind == "mfcc_delta":
                put_stats(out["mfcc"]["delta"], i, stat, v)
            else:
                put_stats(out["mfcc"]["delta2"], i, stat, v)
            continue

        # MFCC scalar aliases (e.g., mfcc_1 == mfcc_1_mean). We prefer the structured stats from mfcc_*_mean/std/min/max,
        # so we do not preserve these duplicates under misc.
        m = _MFCC_SCALAR_RE.match(k)
        if m:
            i = str(int(m.group("i")))
            # If coeff stats exist, mfcc_{i} is redundant. If not, store it as mean (best-effort).
            coeff = out.get("mfcc", {}).get("coeff") if isinstance(out.get("mfcc"), dict) else None
            if isinstance(coeff, dict) and isinstance(coeff.get(i), dict) and "mean" in coeff.get(i, {}):
                continue
            put_stats(out["mfcc"]["coeff"], i, "mean", v)
            continue

        # Mel bands
        m = _MEL_BAND_RE.match(k)
        if m:
            i = str(int(m.group("i")))
            stat = m.group("stat")
            put_stats(out["mel"]["bands_db"], i, stat, v)
            continue

        # Spectral contrast bands
        m = _SPECTRAL_CONTRAST_RE.match(k)
        if m:
            i = str(int(m.group("i")))
            stat = m.group("stat")
            put_stats(_ensure_dict(out["spectral"], "contrast_db"), i, stat, v)
            continue

        # Generic *_mean/_std/_min/_max stats
        m = _STAT_SUFFIX_RE.match(k)
        if m:
            base = m.group("base")
            stat = m.group("stat")

            # route common bases to families
            # MFCC vector convenience stats (legacy: mfcc_mean / mfcc_std) - keep under mfcc to avoid duplication in misc.stats.
            if base == "mfcc" and stat in {"mean", "std"}:
                _ensure_dict(out["mfcc"], "summary")[stat] = v
                continue
            # Pitch aliases (legacy: pitch_mean/pitch_std and fundamental_frequency_mean/std) - keep under pitch.
            if base == "pitch":
                _ensure_dict(out["pitch"], "pitch_hz_stats")[stat] = v
                continue
            if base == "fundamental_frequency":
                _ensure_dict(out["pitch"], "f0_hz_stats")[stat] = v
                continue
            # DC offset is a time-domain waveform property.
            if base == "dc_offset":
                put_stats(out["time_domain"], base, stat, v)
                continue
            # Pause/speech segment duration stats are segmentation properties.
            if base in {"pause_duration", "speech_segment_duration"}:
                put_stats(out["segmentation"], base, stat, v)
                continue
            if base in {"zero_crossing_rate", "rms", "energy"}:
                put_stats(out["time_domain"], base, stat, v)
                continue
            if base.startswith("spectral_") or base.startswith("spectral"):
                # Examples: spectral_centroid_hz_mean, spectral_flux_mean, spectral_flatness_mean, etc.
                # Keep the base name as-is inside spectral.
                put_stats(out["spectral"], base, stat, v)
                continue
            if base in {"pitch_hz", "voiced_prob"}:
                put_stats(_ensure_dict(out["pitch"], base), "stats", stat, v)
                continue
            if base in {"hnr_db"}:
                put_stats(_ensure_dict(out["voice_quality"], base), "stats", stat, v)
                continue
            if base in {"mel_spectrogram_db"}:
                put_stats(out["mel"], "spectrogram_db", stat, v)
                continue

            # Otherwise: store as misc stat-group.
            put_stats(_ensure_dict(misc, "stats"), base, stat, v)
            continue

        # Segmentation / pause / speech segment fields
        if k.startswith("pause_") or k.startswith("speech_segment_") or k in {
            "silence_duration_ratio",
            "voice_activity_ratio",
            "speaking_duration",
            "listening_duration",
            "num_silence_segments",
            "silence_segment_avg_duration",
            "silence_segment_std_duration",
            "longest_silence_duration",
            "silence_flag",
            "speech_to_silence_ratio",
        }:
            out["segmentation"][k] = v
            continue

        # Background/environment flags
        if k in {"echo_score", "echo_detected", "indoor_detected"}:
            out["environment"][k] = v
            continue
        if k in {"background_sound_id", "siren_detected", "traffic_detected", "music_detected", "tv_radio_detected"}:
            out["background"][k] = v
            continue

        # Diarization keys
        if k.startswith("diarization_") or k.startswith("pyannote_diarization_"):
            out["diarization"][k] = v
            continue

        # Quality/noise
        if k in {
            "snr_db_est",
            "average_audio_snr_db",
            "background_noise_energy",
            "background_noise_intensity",
            "noise_floor_db",
            "noise_intensity",
            "noise_type",
            "background_noise_type",
            "dropout_frames",
            "dropout_frames_count",
            "rms_loudness_sone",
            "frames_processed",
        }:
            out["quality"][k] = v
            continue

        # Pitch / voice quality scalars
        if k in {
            "pitch_instability",
            "pitch_mean",
            "pitch_std",
            "pitch_hz",
            "f0_hz",
            "pitch_range_hz",
            "pitch_slope_hz_per_sec",
            "pitch_variance_contribution",
            "pitch_contour_type",
            "vibrato_frequency_hz",
            "vibrato_depth_hz",
            "vibrato_frequency",
            "vibrato_depth",
            "pitch_vibrato_freq",
            "f0_vibrato_rate",
            "f0_vibrato_extent",
            "tempo",
            "tempo_bpm_est",
            "onset_count",
            "speech_rate_wpm_est",
            "speech_rate_wpm",
            "speech_rate",
            "articulation_rate_wpm",
            "speech_rate_increase_contribution",
        }:
            out["pitch"][k] = v
            continue

        if k in {
            "hnr",
            "nhr",
            "harmonic_to_noise_ratio_mean_db",
            "jitter_local",
            "shimmer_local",
            "jitter",
            "shimmer",
            "jitter_mean_percent",
            "shimmer_mean_percent",
            "voice_jitter_percent",
            "voice_shimmer_percent",
            "jitter_contribution",
            "shimmer_contribution",
            "voice_quality_roughness",
            "voice_quality_breathiness",
            "voice_quality_strain",
            "voice_strain",
            "formant_frequencies_hz",
            "formant_frequencies",
        }:
            out["voice_quality"][k] = v
            continue

        # Spectral convenience aliases
        if k in {"bandwidth", "flux", "flatness", "spectral_contrast_mean", "spectral_contrast", "freq_response_flatness"}:
            out["spectral"][k] = v
            continue
        # Avoid overwriting stats dicts created from spectral_*_{mean,std,min,max}.
        if k in {"spectral_flatness", "spectral_flux"}:
            if isinstance(out["spectral"].get(k), dict):
                continue
            out["spectral"][k] = v
            continue

        # Everything else (preserve)
        misc[k] = v

    if misc:
        out["misc"] = misc

    # Prune empty top-level groups (keeps output compact)
    for key in [
        "time_domain",
        "segmentation",
        "spectral",
        "mel",
        "mfcc",
        "pitch",
        "voice_quality",
        "environment",
        "background",
        "diarization",
        "quality",
    ]:
        v = out.get(key)
        if isinstance(v, dict) and not v:
            out.pop(key, None)
        # special: mel/mfcc have internal dicts; keep if any non-empty
        if key == "mel" and isinstance(v, dict) and v.get("bands_db") == {} and all(k in {"bands_db"} for k in v.keys()):
            out.pop("mel", None)
        if key == "mfcc" and isinstance(v, dict) and all(isinstance(v.get(k2), dict) and not v.get(k2) for k2 in ["coeff", "delta", "delta2"]) and len(v.keys()) == 3:
            out.pop("mfcc", None)

    return out


def flatten_feature_row_v2(nested_row: dict[str, Any]) -> dict[str, Any]:
    """
    Flatten a nested v2 structure back into the legacy v1 flat keyspace.

    This is primarily used to keep interpreter logic and older tools working without rewriting
    every consumer at once.
    """
    out: dict[str, Any] = {}

    # If a legacy flat payload is embedded, prefer it (fast path).
    legacy = nested_row.get("_flat")
    if isinstance(legacy, dict):
        return dict(legacy)

    # meta passthrough
    meta = nested_row.get("meta")
    if isinstance(meta, dict):
        out.update(meta)

    # trajectories passthrough
    traj = nested_row.get("trajectories")
    if isinstance(traj, dict):
        out.update(traj)

    def emit_stats(prefix: str, stats: dict[str, Any]) -> None:
        for s in _STAT_KEYS:
            if s in stats:
                out[f"{prefix}_{s}"] = stats.get(s)

    # time_domain
    td = nested_row.get("time_domain")
    if isinstance(td, dict):
        for base, stats in td.items():
            if isinstance(stats, dict):
                emit_stats(base, stats)
            else:
                out[base] = stats

    # segmentation (mostly flat-ish; some entries may be {mean,std,min,max} stats dicts)
    seg = nested_row.get("segmentation")
    if isinstance(seg, dict):
        for k, v in seg.items():
            if isinstance(v, dict) and set(v.keys()).issubset(set(_STAT_KEYS)):
                emit_stats(str(k), v)
            else:
                out[k] = v

    # spectral: stats bases are already the legacy base names
    spec = nested_row.get("spectral")
    if isinstance(spec, dict):
        for base, val in spec.items():
            if isinstance(val, dict) and set(val.keys()).issubset(set(_STAT_KEYS)):
                emit_stats(base, val)
            else:
                # include convenience scalar/vector fields as-is
                if base == "contrast_db":
                    continue
                out[base] = val
        # contrast sub-bands
        contrast = spec.get("contrast_db")
        if isinstance(contrast, dict):
            for band, stats in contrast.items():
                if isinstance(stats, dict):
                    emit_stats(f"spectral_contrast_{int(band)}", stats)
        # legacy scalar: spectral_contrast_mean
        sc = spec.get("spectral_contrast")
        if isinstance(sc, list) and sc:
            nums = [x for x in sc if isinstance(x, (int, float))]
            if nums:
                out.setdefault("spectral_contrast_mean", sum(nums) / float(len(nums)))
        # legacy scalar aliases: spectral_flatness (mean) and spectral_flux (mean)
        if "spectral_flatness_mean" in out:
            out.setdefault("spectral_flatness", out["spectral_flatness_mean"])
        if "spectral_flux_mean" in out:
            out.setdefault("spectral_flux", out["spectral_flux_mean"])

    # mel
    mel = nested_row.get("mel")
    if isinstance(mel, dict):
        spectro = mel.get("spectrogram_db")
        if isinstance(spectro, dict):
            emit_stats("mel_spectrogram_db", spectro)
        bands = mel.get("bands_db")
        if isinstance(bands, dict):
            for band, stats in bands.items():
                if isinstance(stats, dict):
                    emit_stats(f"mel_band_{int(band)}_db", stats)

    # mfcc
    mfcc = nested_row.get("mfcc")
    if isinstance(mfcc, dict):
        summary = mfcc.get("summary")
        if isinstance(summary, dict):
            if "mean" in summary:
                out["mfcc_mean"] = summary.get("mean")
            if "std" in summary:
                out["mfcc_std"] = summary.get("std")
        coeff = mfcc.get("coeff")
        if isinstance(coeff, dict):
            for i, stats in coeff.items():
                if isinstance(stats, dict):
                    emit_stats(f"mfcc_{int(i)}", stats)
                    # legacy scalar alias: mfcc_{i} == mfcc_{i}_mean
                    mk = f"mfcc_{int(i)}_mean"
                    if mk in out:
                        out.setdefault(f"mfcc_{int(i)}", out.get(mk))
        d1 = mfcc.get("delta")
        if isinstance(d1, dict):
            for i, stats in d1.items():
                if isinstance(stats, dict):
                    emit_stats(f"mfcc_delta_{int(i)}", stats)
        d2 = mfcc.get("delta2")
        if isinstance(d2, dict):
            for i, stats in d2.items():
                if isinstance(stats, dict):
                    emit_stats(f"mfcc_delta2_{int(i)}", stats)

    # pitch: handle nested stats helpers inside the group
    pitch = nested_row.get("pitch")
    if isinstance(pitch, dict):
        # legacy pitch_mean/pitch_std (and friends)
        phs = pitch.get("pitch_hz_stats")
        if isinstance(phs, dict):
            emit_stats("pitch", phs)
            emit_stats("pitch_hz", phs)
        f0s = pitch.get("f0_hz_stats")
        if isinstance(f0s, dict):
            emit_stats("fundamental_frequency", f0s)
        vp = pitch.get("voiced_prob")
        if isinstance(vp, dict) and isinstance(vp.get("stats"), dict):
            emit_stats("voiced_prob", vp.get("stats"))
        for k, v in pitch.items():
            if k in {"pitch_hz_stats", "f0_hz_stats", "voiced_prob"}:
                continue
            out[k] = v
        # legacy scalar alias: fundamental_frequency
        if "fundamental_frequency_mean" in out:
            out.setdefault("fundamental_frequency", out["fundamental_frequency_mean"])
        elif "f0_hz" in out:
            out.setdefault("fundamental_frequency", out["f0_hz"])
        # pitch_hz_* in legacy flat comes from per-frame pitch contour stats. We only preserve mean/std via pitch_hz_stats.
        # Best-effort: derive min/max from the pitch contour trajectory if available.
        if "pitch_hz_min" not in out or "pitch_hz_max" not in out:
            traj = out.get("pitch_contour_trajectory")
            if isinstance(traj, list):
                vals = [x for x in traj if isinstance(x, (int, float))]
                if vals:
                    out.setdefault("pitch_hz_min", min(vals))
                    out.setdefault("pitch_hz_max", max(vals))

    # voice_quality / environment / background / diarization / quality are dicts of flat-ish values
    for grp in ("voice_quality", "environment", "background", "diarization", "quality"):
        v = nested_row.get(grp)
        if isinstance(v, dict):
            # If a value is a nested stats object (e.g., hnr_db: {stats:{...}}), flatten it.
            for k, vv in v.items():
                if isinstance(vv, dict) and isinstance(vv.get("stats"), dict):
                    emit_stats(str(k), vv.get("stats"))
                else:
                    out[k] = vv

    # misc passthrough (including misc.stats if present)
    misc = nested_row.get("misc")
    if isinstance(misc, dict):
        stats = misc.get("stats")
        if isinstance(stats, dict):
            for base, st in stats.items():
                if isinstance(st, dict):
                    emit_stats(str(base), st)
        for k, v in misc.items():
            if k == "stats":
                continue
            out[k] = v

    # Re-introduce a few legacy voice-quality aliases for compatibility with older consumers.
    if "formant_frequencies_hz" in out and "formant_frequencies" not in out:
        out["formant_frequencies"] = out["formant_frequencies_hz"]
    if "hnr_db_mean" in out:
        out.setdefault("hnr", out["hnr_db_mean"])
        out.setdefault("harmonic_to_noise_ratio_mean_db", out["hnr_db_mean"])
    if "jitter_local" in out:
        out.setdefault("jitter", out["jitter_local"])
    if "shimmer_local" in out:
        out.setdefault("shimmer", out["shimmer_local"])
    if "jitter_mean_percent" in out:
        out.setdefault("voice_jitter_percent", out["jitter_mean_percent"])
    if "shimmer_mean_percent" in out:
        out.setdefault("voice_shimmer_percent", out["shimmer_mean_percent"])
    if "voice_quality_strain" in out:
        out.setdefault("voice_strain", out["voice_quality_strain"])

    return out


