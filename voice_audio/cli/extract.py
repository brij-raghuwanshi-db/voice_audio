#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ is None or __package__ == "":  # allow direct execution: python3 voice_audio/cli/extract.py
    # repo_root/voice_audio/cli/extract.py -> add repo_root to sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from voice_audio.extraction.extract import ExtractConfig, dumps_json, extract_non_ml_features  # noqa: E402


def _iter_wavs(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    wavs = sorted([p for p in path.rglob("*.wav") if p.is_file()])
    return wavs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Extract non-ML (DSP/heuristic) features from WAV files.")
    ap.add_argument("--input", required=True, help="WAV file or directory to scan for *.wav")
    ap.add_argument("--output", required=True, help="Output JSONL path")
    ap.add_argument(
        "--output-format",
        choices=["nested", "flat", "both"],
        default="nested",
        help="Feature output format. nested=v2 grouped JSON, flat=legacy v1, both=include nested plus _flat payload (default nested).",
    )
    ap.add_argument("--include-audio-bytes", action="store_true", help="Include audio_bytes_base64 (large)")
    ap.add_argument("--include-trajectories", action="store_true", help="Include pitch/energy trajectories (large)")
    ap.add_argument("--include-diarization", action="store_true", help="Include lightweight diarization (MFCC + k-means)")
    ap.add_argument(
        "--diarization-speakers",
        type=int,
        default=None,
        help="Force number of speakers for diarization (default: auto)",
    )
    ap.add_argument(
        "--diarization-max-speakers",
        type=int,
        default=4,
        help="Max speakers to consider when auto-selecting (default 4)",
    )
    ap.add_argument(
        "--diarization-min-seg-ms",
        type=float,
        default=400.0,
        help="Minimum speaker segment duration for smoothing/merging (ms, default 400)",
    )
    ap.add_argument(
        "--include-diarization-trajectory",
        action="store_true",
        help="Include diarization_speaker_trajectory (large; aligns with trajectory-hz)",
    )
    ap.add_argument(
        "--include-pyannote-diarization",
        action="store_true",
        help="Include ML diarization using pyannote.audio pre-trained pipeline (requires extra deps + model access)",
    )
    ap.add_argument(
        "--pyannote-model-id",
        default="pyannote/speaker-diarization-community-1",
        help="pyannote diarization model id (Hugging Face), e.g., pyannote/speaker-diarization-community-1",
    )
    ap.add_argument(
        "--pyannote-token-env",
        default="HUGGINGFACE_TOKEN",
        help="Environment variable name containing Hugging Face token for gated models (default HUGGINGFACE_TOKEN)",
    )
    ap.add_argument(
        "--include-pyannote-diarization-trajectory",
        action="store_true",
        help="Include pyannote_diarization_speaker_trajectory (aligned to trajectory-hz; large)",
    )
    ap.add_argument("--trajectory-hz", type=float, default=10.0, help="Trajectory sampling rate (Hz, default 10)")
    ap.add_argument("--psap-location", default=None, help="Optional PSAP/location tag to attach (metadata)")
    ap.add_argument("--meta", action="append", default=[], help="Extra metadata key=value (repeatable)")
    ap.add_argument("--frame-ms", type=float, default=25.0, help="Frame length in ms (default 25)")
    ap.add_argument("--hop-ms", type=float, default=10.0, help="Hop length in ms (default 10)")
    ap.add_argument("--n-fft", type=int, default=512, help="FFT size (default 512)")
    ap.add_argument("--n-mels", type=int, default=40, help="Mel bands for MFCC (default 40)")
    ap.add_argument("--n-mfcc", type=int, default=13, help="Number of MFCCs (default 13)")
    ap.add_argument("--silence-db", type=float, default=-40.0, help="Silence threshold in dB rel-to-max RMS (default -40)")
    args = ap.parse_args(argv)

    in_path = Path(args.input).expanduser().resolve()
    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    wavs = _iter_wavs(in_path)
    if not wavs:
        print(f"No .wav files found under: {in_path}", file=sys.stderr)
        return 2

    cfg = ExtractConfig(
        frame_length_sec=float(args.frame_ms) / 1000.0,
        hop_length_sec=float(args.hop_ms) / 1000.0,
        n_fft=int(args.n_fft),
        n_mels=int(args.n_mels),
        n_mfcc=int(args.n_mfcc),
        silence_db_threshold=float(args.silence_db),
        include_audio_bytes_base64=bool(args.include_audio_bytes),
        include_trajectories=bool(args.include_trajectories),
        trajectory_hz=float(args.trajectory_hz),
        include_diarization=bool(args.include_diarization),
        diarization_max_speakers=int(args.diarization_max_speakers),
        diarization_num_speakers=int(args.diarization_speakers) if args.diarization_speakers is not None else None,
        diarization_min_segment_sec=float(args.diarization_min_seg_ms) / 1000.0,
        include_diarization_trajectory=bool(args.include_diarization_trajectory),
        include_pyannote_diarization=bool(args.include_pyannote_diarization),
        pyannote_model_id=str(args.pyannote_model_id),
        pyannote_use_auth_token_env=str(args.pyannote_token_env),
        include_pyannote_diarization_trajectory=bool(args.include_pyannote_diarization_trajectory),
        output_format=str(args.output_format),
    )

    extra_meta: dict[str, object] = {}
    if args.psap_location:
        extra_meta["psap_location"] = str(args.psap_location)
    for kv in args.meta:
        if "=" not in kv:
            continue
        k, v = kv.split("=", 1)
        k = k.strip()
        v = v.strip()
        if not k:
            continue
        extra_meta[k] = v

    n_ok = 0
    n_err = 0
    with out_path.open("w", encoding="utf-8") as f:
        for wav in wavs:
            try:
                feats = extract_non_ml_features(str(wav), cfg=cfg, extra_metadata=extra_meta)
                f.write(dumps_json(feats) + "\n")
                n_ok += 1
            except Exception as e:
                n_err += 1
                err_row = {"path": str(wav), "error": str(e)}
                f.write(dumps_json(err_row) + "\n")

    print(f"Wrote JSONL: {out_path}")
    print(f"Processed: ok={n_ok}, error={n_err}")
    return 0 if n_err == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())


