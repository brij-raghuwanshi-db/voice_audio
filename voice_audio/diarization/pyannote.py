from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PyannoteSegment:
    speaker_id: str
    start_sec: float
    end_sec: float
    duration_sec: float


@dataclass(frozen=True)
class PyannoteDiarizationResult:
    model_id: str
    speaker_ids: list[str]
    speaker_durations_sec: list[float]
    speaker_time_ratio: list[float]
    segments: list[PyannoteSegment]


def diarize_with_pyannote(
    wav_path: str,
    *,
    model_id: str,
    auth_token: str | None,
    duration_sec: float,
) -> PyannoteDiarizationResult:
    """
    Run speaker diarization using pyannote.audio pre-trained pipelines.

    Facts / assumptions (documented upstream in README):
    - This is ML inference using pre-trained models (not "non-ML").
    - Most commonly-used pyannote diarization pipelines are distributed via Hugging Face and require
      accepting model terms and using an auth token. See pyannote documentation/blog.
    """
    try:
        from pyannote.audio import Pipeline  # type: ignore
    except Exception as e:  # pragma: no cover
        raise RuntimeError(
            "pyannote.audio is not installed. Install it (and its dependencies) before using --include-pyannote-diarization."
        ) from e

    # Note: Pipeline.from_pretrained signature uses `use_auth_token` in common examples/docs.
    # We keep auth_token optional: public models might work without it; gated models require it.
    pipeline = Pipeline.from_pretrained(model_id, use_auth_token=auth_token)

    diarization = pipeline(wav_path)

    segs: list[PyannoteSegment] = []
    for segment, _, speaker in diarization.itertracks(yield_label=True):
        start = float(segment.start)
        end = float(segment.end)
        end = min(end, float(duration_sec))
        dur = max(0.0, end - start)
        if dur <= 0:
            continue
        segs.append(PyannoteSegment(speaker_id=str(speaker), start_sec=start, end_sec=end, duration_sec=dur))

    # Aggregate speaker times
    dur_by: dict[str, float] = {}
    for s in segs:
        dur_by[s.speaker_id] = dur_by.get(s.speaker_id, 0.0) + float(s.duration_sec)

    # Sort speakers by descending time, relabeling not performed (keep pyannote labels stable)
    speaker_ids = sorted(dur_by.keys(), key=lambda k: -dur_by[k])
    speaker_durations = [float(dur_by[s]) for s in speaker_ids]
    speaker_ratios = [d / max(float(duration_sec), 1e-9) for d in speaker_durations]

    return PyannoteDiarizationResult(
        model_id=str(model_id),
        speaker_ids=speaker_ids,
        speaker_durations_sec=speaker_durations,
        speaker_time_ratio=speaker_ratios,
        segments=segs,
    )


def segments_to_trajectory(
    segments: list[PyannoteSegment],
    *,
    duration_sec: float,
    step_hz: float,
) -> list[str | None]:
    """
    Convert diarization segments to a fixed-rate speaker trajectory aligned to (step_hz).
    Returns list of speaker_id strings or None for non-speech.
    Overlaps are resolved by 'last segment wins' (simple).
    """
    step_hz = float(step_hz)
    if step_hz <= 0:
        raise ValueError("step_hz must be positive")
    n = int(round(float(duration_sec) * step_hz))
    traj: list[str | None] = [None] * max(0, n)
    for s in segments:
        a = int(max(0, round(s.start_sec * step_hz)))
        b = int(min(n, round(s.end_sec * step_hz)))
        for i in range(a, b):
            traj[i] = s.speaker_id
    return traj


def result_to_feature_fields(
    res: PyannoteDiarizationResult,
    *,
    include_trajectory: bool,
    trajectory_hz: float,
    duration_sec: float,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "pyannote_diarization_enabled": True,
        "pyannote_diarization_model_id": res.model_id,
        "pyannote_diarization_speaker_ids": res.speaker_ids,
        "pyannote_diarization_speaker_durations_sec": res.speaker_durations_sec,
        "pyannote_diarization_speaker_time_ratio": res.speaker_time_ratio,
        "pyannote_diarization_segments": [
            {
                "speaker_id": s.speaker_id,
                "start_sec": s.start_sec,
                "end_sec": s.end_sec,
                "duration_sec": s.duration_sec,
            }
            for s in res.segments
        ],
    }
    if include_trajectory:
        out["pyannote_diarization_speaker_trajectory"] = segments_to_trajectory(
            res.segments, duration_sec=float(duration_sec), step_hz=float(trajectory_hz)
        )
    else:
        out["pyannote_diarization_speaker_trajectory"] = None
    return out


