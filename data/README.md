## data/

This directory contains **sample data** in a consistent, per-sample structure:

`data/samples/<sample_id>/`

- `audio/`: input WAV(s)
- `extracted/`: extractor outputs (JSON/JSONL)
- `interpreted/`: interpreter outputs (Markdown report + findings JSON)

The goal is that everything derived from a WAV lives “next to” that WAV (same sample directory).


