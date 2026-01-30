from __future__ import annotations

import json
import os
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from voice_audio.core import dsp
from voice_audio.core.wav_io import read_wav_pcm16
from voice_audio.extraction.extract import ExtractConfig, extract_non_ml_features
from voice_audio.interpretation.rules import findings_to_markdown, interpret_features
from voice_audio.utils.feature_nesting import flatten_feature_row_v2


def _jsonable_findings(findings: list[Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for f in findings:
        # Finding is a dataclass in voice_audio.interpretation.rules
        out.append(
            {
                "key": getattr(f, "key", None),
                "severity": getattr(f, "severity", None),
                "title": getattr(f, "title", None),
                "evidence": getattr(f, "evidence", None),
                "interpretation": getattr(f, "interpretation", None),
            }
        )
    return out


def _flat_row(row: dict[str, Any]) -> dict[str, Any]:
    if isinstance(row, dict) and row.get("schema_version") == 2:
        return flatten_feature_row_v2(row)
    return row


def _clean_jsonable(v: Any) -> Any:
    """
    Ensure the object can be JSON-serialized: converts NaN/Inf to null and coerces numpy scalars.
    """
    if isinstance(v, float) and (not np.isfinite(v)):
        return None
    if isinstance(v, (np.floating, np.integer)):
        return v.item()
    if isinstance(v, dict):
        return {str(k): _clean_jsonable(vv) for k, vv in v.items()}
    if isinstance(v, list):
        return [_clean_jsonable(x) for x in v]
    return v


def _store_dir() -> Path:
    # Default: repo_root/webapp/backend_store
    p = os.environ.get("VOICE_AUDIO_STORE_DIR")
    base = Path(p) if p else Path(__file__).resolve().parents[1] / "backend_store"
    base.mkdir(parents=True, exist_ok=True)
    return base


def _persist_analysis(payload: dict[str, Any]) -> dict[str, Any]:
    """
    Persist a single analysis payload to disk and return storage metadata.
    """
    base = _store_dir()
    analysis_id = str(uuid.uuid4())
    out_dir = base / analysis_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "analysis.json"

    data = _clean_jsonable(payload)
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"analysis_id": analysis_id, "stored_path": str(out_path)}


def _extract_events(row: dict[str, Any]) -> dict[str, Any]:
    """
    Provide a UI-friendly list of timeline regions/markers derived from extracted features.

    This intentionally only uses features that actually exist in this repo today (no hallucinated events).
    """
    flat = _flat_row(row)

    regions: list[dict[str, Any]] = []

    # Dropouts (digital zero-runs)
    dropouts = flat.get("dropout_frames")
    if isinstance(dropouts, list):
        for i, seg in enumerate(dropouts):
            if not isinstance(seg, dict):
                continue
            s = seg.get("start_sec")
            e = seg.get("end_sec")
            if isinstance(s, (int, float)) and isinstance(e, (int, float)) and e > s:
                regions.append(
                    {
                        "id": f"dropout_{i}",
                        "kind": "dropout",
                        "label": "Dropout",
                        "start_sec": float(s),
                        "end_sec": float(e),
                        "severity": "warning",
                        "meta": {"duration_sec": float(seg.get("duration_sec")) if isinstance(seg.get("duration_sec"), (int, float)) else None},
                    }
                )

    # Diarization segments (baseline or pyannote)
    diar_segs = None
    diar_source = None
    if isinstance(flat.get("pyannote_diarization_enabled"), bool) and flat.get("pyannote_diarization_enabled") is True:
        diar_segs = flat.get("pyannote_diarization_segments")
        diar_source = "pyannote"
    if diar_segs is None:
        diar_segs = flat.get("diarization_segments")
        diar_source = "baseline"

    if isinstance(diar_segs, list):
        for i, seg in enumerate(diar_segs):
            if not isinstance(seg, dict):
                continue
            s = seg.get("start_sec")
            e = seg.get("end_sec")
            spk = seg.get("speaker_id")
            if isinstance(s, (int, float)) and isinstance(e, (int, float)) and e > s:
                regions.append(
                    {
                        "id": f"spk_{i}",
                        "kind": "speaker",
                        "label": f"{spk}" if spk is not None else "Speaker",
                        "start_sec": float(s),
                        "end_sec": float(e),
                        "severity": "info",
                        "meta": {"source": diar_source},
                    }
                )

    return {"regions": regions}


def _contiguous_regions(mask: np.ndarray, *, hz: float) -> list[tuple[float, float]]:
    """
    mask: boolean array on a uniform timeline at `hz`.
    Returns [(start_sec, end_sec), ...] with end exclusive-ish.
    """
    if mask.size == 0:
        return []
    m = mask.astype(bool)
    diff = np.diff(m.astype(np.int8), prepend=0, append=0)
    starts = np.where(diff == 1)[0]
    ends = np.where(diff == -1)[0]
    out: list[tuple[float, float]] = []
    for s, e in zip(starts.tolist(), ends.tolist()):
        if e <= s:
            continue
        out.append((float(s) / hz, float(e) / hz))
    return out


def _evidence_overlays(
    *,
    wav_path: str,
    features: dict[str, Any],
    trajectory_hz: float,
) -> dict[str, Any]:
    """
    Compute *time-local* evidence proxies/overlays for charting.

    Important: these overlays are heuristics derived from audio-only DSP and should be presented
    as "likelihood/proxy", not ground truth labels.
    """
    flat = _flat_row(features)
    hz = float(trajectory_hz)

    pitch_traj = flat.get("pitch_contour_trajectory")
    energy_traj = flat.get("energy_contour_trajectory")
    if not isinstance(pitch_traj, list):
        pitch_traj = None
    if not isinstance(energy_traj, list):
        energy_traj = None

    n = max(len(pitch_traj) if pitch_traj else 0, len(energy_traj) if energy_traj else 0)
    if n <= 0:
        return {"series": {}, "regions": []}

    # ---- Siren proxy series (band-power ratio 600-1600 Hz / total) ----
    # We compute a coarse time series at `trajectory_hz` to align with charts.
    try:
        info, y = read_wav_pcm16(wav_path)
        sr = int(info.sample_rate)

        # Use STFT that matches the extractor defaults (25ms window, 10ms hop).
        frame_len = max(16, int(round(0.025 * sr)))
        hop_len = max(8, int(round(0.010 * sr)))
        st = dsp.stft_mag_power(y, sr=sr, n_fft=512, hop_length=hop_len, win_length=frame_len)
        freqs = st.freqs_hz
        P = st.power  # (n_frames, n_bins)

        if P.size:
            total_pow = (np.sum(P, axis=1) + 1e-12).astype(np.float32)
            band = (np.sum(P[:, (freqs >= 600.0) & (freqs <= 1600.0)], axis=1) / total_pow).astype(np.float32)
        else:
            band = np.zeros((0,), dtype=np.float32)

        # Downsample band ratio to `hz` using simple block-mean on the STFT frame rate.
        stft_hz = sr / float(hop_len)
        step = max(1, int(round(stft_hz / max(hz, 1e-6))))
        band_ds = []
        for i in range(0, int(band.size), step):
            chunk = band[i : i + step]
            if chunk.size:
                band_ds.append(float(np.mean(chunk)))
        siren_band_ratio = np.array(band_ds, dtype=np.float32)
    except Exception:
        siren_band_ratio = np.zeros((n,), dtype=np.float32)

    # Pad/trim to match trajectory length n
    if siren_band_ratio.size < n:
        siren_band_ratio = np.pad(siren_band_ratio, (0, n - siren_band_ratio.size), mode="edge")
    elif siren_band_ratio.size > n:
        siren_band_ratio = siren_band_ratio[:n]

    # Threshold: only highlight if global extractor found a siren OR the band ratio strongly indicates it.
    global_siren = bool(flat.get("siren_detected") is True or flat.get("background_sound_id") == "SIREN")
    # Heuristic threshold tuned for telephony bandwidth; can be adjusted.
    siren_thr = 0.22
    siren_mask = siren_band_ratio >= siren_thr
    if not global_siren:
        # Be conservative: require stronger evidence if global detector didn't trigger.
        siren_mask = siren_band_ratio >= 0.30

    # ---- Stress proxy series ----
    # We cannot localize the interpreter's stress_score exactly (it's computed from global features),
    # so we compute a time-local "stress proxy" based on bursts + pitch instability.
    energy = np.array([float(x) if isinstance(x, (int, float)) and np.isfinite(x) else np.nan for x in (energy_traj or [])], dtype=np.float32)
    if energy.size < n:
        energy = np.pad(energy, (0, n - energy.size), mode="constant", constant_values=np.nan)
    elif energy.size > n:
        energy = energy[:n]

    pitch = np.array([float(x) if isinstance(x, (int, float)) and np.isfinite(x) else np.nan for x in (pitch_traj or [])], dtype=np.float32)
    if pitch.size < n:
        pitch = np.pad(pitch, (0, n - pitch.size), mode="constant", constant_values=np.nan)
    elif pitch.size > n:
        pitch = pitch[:n]

    # Normalize energy to 0..1 using robust percentiles.
    e_valid = energy[np.isfinite(energy)]
    if e_valid.size:
        e_lo = float(np.percentile(e_valid, 10))
        e_hi = float(np.percentile(e_valid, 95))
        e_norm = np.clip((energy - e_lo) / (e_hi - e_lo + 1e-9), 0.0, 1.0)
    else:
        e_norm = np.zeros((n,), dtype=np.float32)

    # Pitch instability proxy: rolling coefficient of variation (std/mean) on voiced frames.
    win = max(5, int(round(hz * 5.0)))  # 5s window
    pitch_cv = np.zeros((n,), dtype=np.float32)
    for i in range(n):
        a = max(0, i - win // 2)
        b = min(n, i + win // 2)
        seg = pitch[a:b]
        seg = seg[np.isfinite(seg)]
        if seg.size >= max(5, win // 4):
            mu = float(np.mean(seg))
            sd = float(np.std(seg))
            pitch_cv[i] = float(sd / max(mu, 1e-6))
        else:
            pitch_cv[i] = 0.0
    # Map CV to 0..1; values ~0.15 stable, ~0.45+ unstable.
    pitch_inst = np.clip((pitch_cv - 0.15) / (0.45 - 0.15 + 1e-9), 0.0, 1.0).astype(np.float32)

    stress_proxy = (0.65 * e_norm + 0.35 * pitch_inst).astype(np.float32)
    # Smooth to avoid "salt and pepper" single-timestep highlights.
    smooth_w = max(3, int(round(hz * 2.0)))  # ~2s
    kernel = (np.ones((smooth_w,), dtype=np.float32) / float(smooth_w)).astype(np.float32)
    stress_proxy_smooth = np.convolve(stress_proxy, kernel, mode="same").astype(np.float32)

    # Only highlight stress segments if the interpreter's global stress_score is meaningfully elevated.
    stress_global = None
    for f in interpret_features(features):
        if getattr(f, "key", None) == "affect.stress_emotion":
            ev = getattr(f, "evidence", {}) or {}
            try:
                stress_global = float(ev.get("stress_score_0_1"))
            except Exception:
                stress_global = None
            break

    stress_thr: float | None
    # Choose the threshold adaptively so the UI can highlight *where* the stress proxy peaks,
    # but only when the global stress assessment is meaningfully elevated.
    if isinstance(stress_global, float) and np.isfinite(stress_global) and stress_global >= 0.55:
        sp = stress_proxy_smooth[np.isfinite(stress_proxy_smooth)]
        if sp.size:
            # Highlight "top stress" slices rather than relying on an absolute threshold (more robust across recordings).
            stress_thr = float(max(0.55, np.percentile(sp, 85)))
        else:
            stress_thr = 0.70
    elif isinstance(stress_global, float) and np.isfinite(stress_global) and stress_global >= 0.35:
        sp = stress_proxy_smooth[np.isfinite(stress_proxy_smooth)]
        stress_thr = float(max(0.70, np.percentile(sp, 92))) if sp.size else 0.80
    else:
        stress_thr = None

    stress_mask = (stress_proxy_smooth >= float(stress_thr)) if stress_thr is not None else np.zeros((n,), dtype=bool)

    regions: list[dict[str, Any]] = []
    for i, (s, e) in enumerate(_contiguous_regions(siren_mask, hz=hz)):
        if (e - s) < 0.8:
            continue
        regions.append(
            {
                "id": f"evidence_siren_{i}",
                "kind": "evidence_siren",
                "label": "Siren evidence (proxy)",
                "start_sec": s,
                "end_sec": e,
                "severity": "critical" if global_siren else "notice",
                "meta": {"threshold": siren_thr, "note": "Band-power ratio 600-1600Hz / total (heuristic)."},
            }
        )
    for i, (s, e) in enumerate(_contiguous_regions(stress_mask, hz=hz)):
        if (e - s) < 0.6:
            continue
        regions.append(
            {
                "id": f"evidence_stress_{i}",
                "kind": "evidence_stress",
                "label": "Stress evidence (proxy peak)",
                "start_sec": s,
                "end_sec": e,
                "severity": "warning",
                "meta": {"threshold": stress_thr, "global_stress_score_0_1": stress_global},
            }
        )

    return {
        "series": {
            "trajectory_hz": hz,
            "siren_band_ratio_600_1600": siren_band_ratio.tolist(),
            "siren_threshold": siren_thr,
            "stress_proxy": stress_proxy_smooth.tolist(),
            "stress_threshold": stress_thr,
        },
        "regions": regions,
    }


app = FastAPI(title="voice_audio webapp", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"ok": True}


@app.get("/api/analyses")
def list_analyses(limit: int = 50) -> dict[str, Any]:
    """
    List persisted analyses (most recent first).
    """
    limit = int(max(1, min(200, limit)))
    base = _store_dir()
    items: list[dict[str, Any]] = []
    for d in base.iterdir():
        if not d.is_dir():
            continue
        p = d / "analysis.json"
        if not p.exists():
            continue
        try:
            st = p.stat()
            items.append({"analysis_id": d.name, "mtime": float(st.st_mtime), "path": str(p)})
        except Exception:
            continue
    items.sort(key=lambda x: x.get("mtime", 0.0), reverse=True)
    return {"items": items[:limit], "store_dir": str(base)}


@app.get("/api/analyses/{analysis_id}")
def get_analysis(analysis_id: str) -> dict[str, Any]:
    base = _store_dir()
    p = base / analysis_id / "analysis.json"
    if not p.exists():
        raise HTTPException(status_code=404, detail="analysis_id not found")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read stored analysis: {e}") from e


@app.post("/api/analyze")
async def analyze(
    file: UploadFile = File(...),
    include_trajectories: bool = True,
    trajectory_hz: float = 10.0,
    include_diarization: bool = True,
    diarization_max_speakers: int = 4,
    include_evidence_overlays: bool = True,
    persist: bool = True,
) -> dict[str, Any]:
    filename = (file.filename or "").lower()
    if not filename.endswith(".wav"):
        raise HTTPException(status_code=400, detail="Only .wav uploads are supported (16-bit PCM WAV).")

    if not (isinstance(trajectory_hz, (int, float)) and 1.0 <= float(trajectory_hz) <= 200.0):
        raise HTTPException(status_code=400, detail="trajectory_hz must be between 1 and 200.")

    # Save to a real path (the extractor works with file paths).
    tmp_path: str | None = None
    try:
        suffix = Path(filename).suffix or ".wav"
        with tempfile.NamedTemporaryFile(prefix="voice_audio_", suffix=suffix, delete=False) as f:
            tmp_path = f.name
            data = await file.read()
            f.write(data)

        t0 = time.time()
        cfg = ExtractConfig(
            include_trajectories=bool(include_trajectories),
            trajectory_hz=float(trajectory_hz),
            include_diarization=bool(include_diarization),
            diarization_max_speakers=int(diarization_max_speakers),
            include_diarization_trajectory=bool(include_diarization and include_trajectories),
            # Keep nested v2 (human-friendly) plus embed legacy `_flat` for consumers.
            output_format="both",
        )

        features = extract_non_ml_features(tmp_path, cfg=cfg, extra_metadata={"original_filename": file.filename})
        findings = interpret_features(features)
        report_md = findings_to_markdown(findings)
        t1 = time.time()

        # Timeline metadata for UI charting.
        flat = _flat_row(features)
        dur = flat.get("duration_sec")
        duration_sec = float(dur) if isinstance(dur, (int, float)) else None

        pitch_traj = flat.get("pitch_contour_trajectory")
        energy_traj = flat.get("energy_contour_trajectory")
        n_points = None
        if isinstance(pitch_traj, list):
            n_points = len(pitch_traj)
        if isinstance(energy_traj, list):
            n_points = max(n_points or 0, len(energy_traj))
        if n_points == 0:
            n_points = None

        events = _extract_events(features)
        evidence = {"series": {}, "regions": []}
        if include_evidence_overlays and include_trajectories:
            evidence = _evidence_overlays(wav_path=tmp_path, features=features, trajectory_hz=float(trajectory_hz))
            # Merge evidence regions into events for a single "overlay" stream in the UI.
            ev_regs = evidence.get("regions")
            if isinstance(ev_regs, list):
                events["regions"] = (events.get("regions") or []) + ev_regs

        payload: dict[str, Any] = {
            "features": features,
            "findings": _jsonable_findings(findings),
            "report_markdown": report_md,
            "timeline": {
                "duration_sec": duration_sec,
                "trajectory_hz": float(trajectory_hz) if include_trajectories else None,
                "trajectory_points": n_points,
            },
            "events": events,
            "evidence": evidence.get("series") if isinstance(evidence, dict) else {},
            "meta": {
                "original_filename": file.filename,
                "created_at_epoch_sec": float(t1),
                "analyze_duration_ms": int(round((t1 - t0) * 1000.0)),
            },
        }
        stored: dict[str, Any] | None = None
        if persist:
            stored = _persist_analysis(payload)
            payload["meta"]["analysis_id"] = stored.get("analysis_id")
            payload["meta"]["persisted"] = True
        else:
            payload["meta"]["persisted"] = False

        return payload
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass


