#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

if __package__ is None or __package__ == "":  # allow direct execution
    # repo_root/voice_audio/spec/generate_docs.py -> add repo_root to sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from voice_audio.spec.feature_spec import ml_only_fields_to_defer, non_ml_feature_defs  # noqa: E402


REPO_ROOT = Path(__file__).resolve().parents[2]
GENERATED_DIR = REPO_ROOT / "docs" / "generated"

_GENERATED_BANNER = (
    "<!--\n"
    "AUTO-GENERATED FILE. DO NOT EDIT BY HAND.\n"
    "Source of truth: voice_audio/spec/feature_spec.py\n"
    "Regenerate: python3 -m voice_audio.spec.generate_docs\n"
    "-->\n\n"
)


def _md_escape(s: str) -> str:
    return s.replace("|", "\\|")


def write_docs() -> None:
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)

    defs = non_ml_feature_defs()
    ml_defs = ml_only_fields_to_defer()

    # Spec doc (sections)
    spec_path = GENERATED_DIR / "non_ml_wav_feature_spec.md"
    with spec_path.open("w", encoding="utf-8") as f:
        f.write(_GENERATED_BANNER)
        f.write("## Non-ML WAV Feature Spec (DSP + Heuristics)\n\n")
        f.write(
            "This document describes **all features computed without machine learning** by "
            "`voice_audio/extraction/extract.py`.\n\n"
        )
        f.write("### Key notes\n\n")
        f.write(
            "- **Non-ML only**: everything here is pure DSP, thresholds, and simple heuristics.\n"
            "- **Heuristic detections** (e.g., `siren_detected`) are rule-based and should be tuned per domain.\n"
            "- **ML-only fields** (diarization, ASR keywords, emotion, incident types) are listed at the end.\n\n"
        )

        # group by category
        cats = {}
        for d in defs:
            cats.setdefault(d.category, []).append(d)

        for cat in sorted(cats.keys()):
            f.write(f"### Category: `{cat}`\n\n")
            for d in cats[cat]:
                f.write(f"#### `{d.name}`\n\n")
                f.write(f"- **Type**: `{d.type}`\n")
                if d.unit:
                    f.write(f"- **Unit**: `{d.unit}`\n")
                f.write(f"- **What**: {d.what}\n")
                f.write(f"- **Why it matters for 911**: {d.why_911}\n")
                f.write(f"- **How to compute (non-ML)**: {d.how_compute}\n")
                if d.notes:
                    f.write(f"- **Notes**: {d.notes}\n")
                f.write("\n")

        f.write("### ML-only fields to defer (not computed)\n\n")
        for d in ml_defs:
            f.write(f"#### `{d.name}`\n\n")
            f.write(f"- **Why**: {d.why_911}\n")
            f.write(f"- **Reason**: {d.how_compute}\n\n")

    # Schema doc (table)
    schema_path = GENERATED_DIR / "non_ml_wav_feature_schema.md"
    with schema_path.open("w", encoding="utf-8") as f:
        f.write(_GENERATED_BANNER)
        f.write("## Non-ML WAV Feature Schema\n\n")
        f.write(
            "This schema matches the JSONL output of `python3 -m voice_audio.cli.extract`.\n\n"
        )
        f.write("| name | type | unit | category | description |\n")
        f.write("|---|---:|---:|---|---|\n")
        for d in defs:
            f.write(
                f"| `{_md_escape(d.name)}` | `{_md_escape(d.type)}` | "
                f"`{_md_escape(d.unit or '')}` | `{_md_escape(d.category)}` | {_md_escape(d.what)} |\n"
            )
        f.write("\n")
        f.write("### ML-only (explicitly not computed)\n\n")
        f.write("| name | requires_ml |\n")
        f.write("|---|---:|\n")
        for d in ml_defs:
            f.write(f"| `{_md_escape(d.name)}` | `true` |\n")

    print(f"Wrote: {spec_path}")
    print(f"Wrote: {schema_path}")


def main() -> int:
    write_docs()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


