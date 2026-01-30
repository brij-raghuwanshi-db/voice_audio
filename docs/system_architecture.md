## System architecture (deployment context)

This document summarizes a *possible* Databricks-centric deployment for the **feature extractor** and **feature interpreter** in this repo.

It is intentionally concise and uses the same canonical terms as `docs/glossary.md`.

### What is “in scope” for this repo

- **Feature extraction**: WAV → **feature row** (JSON/JSONL)
- **Interpretation**: feature row → **findings** + **report**

Everything else (ingestion from S3/CTI, streaming, orchestration, model serving, alerting) is *deployment architecture* and can vary by environment.

### Reference architecture (high-level)

- **Ingest**
  - Batch WAVs (e.g., S3) and/or streaming audio frames (e.g., Kafka)
  - Validate WAV headers + basic audio quality metrics
- **Extract**
  - Run `python3 -m voice_audio.cli.extract` (or import `voice_audio.extraction.extract.extract_non_ml_features`)
  - Persist feature rows as JSONL (one row per WAV)
- **Interpret**
  - Run `python3 -m voice_audio.cli.interpret` (or import `voice_audio.interpretation.rules.interpret_features`)
  - Persist findings JSON + Markdown report
- **Downstream**
  - Dashboards / QA review / search / ML training pipelines (out of scope for this repo)

### Legacy draft (full detail)

The previous long-form draft is kept for reference at:

- `docs/archive/sample_legacy.md`


