## Glossary (canonical terms)

This repo standardizes on the terms below. When you see other terms, treat them as aliases.

- **WAV**: 16-bit PCM WAV file (mono or stereo; stereo is downmixed to mono for analysis).
- **Sample**: A named, version-controlled example under `data/samples/<sample_id>/`.
- **Feature extraction / extractor**: The non-ML DSP pipeline that converts a WAV into a JSON object.
- **Feature row**: One JSON object representing the extracted features for one WAV (written as JSONL).
- **JSONL**: “JSON Lines” format: one JSON object per line.
- **Diarization**: “Who spoke when?” time segmentation and speaker labeling.
  - **Baseline diarization**: Non-ML MFCC + k-means approach in this repo.
  - **Pyannote diarization**: Optional ML diarization via `pyannote.audio`.
- **Trajectory**: A downsampled time series exported at `trajectory_hz` (large payload).
- **Interpretation / interpreter**: Rule-based logic that converts a feature row into findings.
- **Finding**: One interpreted result item with `{key, severity, title, evidence, interpretation}`.
- **Report**: A Markdown rendering of findings (human-readable).


