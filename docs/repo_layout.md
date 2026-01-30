## Repo layout (detailed)

### Code

- **Canonical package**: `voice_audio/`
  - `voice_audio/core/`: DSP + WAV IO
  - `voice_audio/extraction/`: feature extraction (WAV → feature row)
  - `voice_audio/diarization/`: baseline diarization + optional pyannote adapter
  - `voice_audio/interpretation/`: rule-based interpretation (feature row → findings/report)
  - `voice_audio/spec/`: canonical feature spec + doc generation
  - `voice_audio/cli/`: command-line entrypoints

### Data

- **Samples**: `data/samples/<sample_id>/`
  - `audio/`, `extracted/`, `interpreted/`

### Docs

- **Canonical**: `docs/architecture.md`, `docs/glossary.md`, `docs/system_architecture.md`
- **Generated**: `docs/generated/`
- **Notes**: `docs/notes/`
- **Archive**: `docs/archive/`
  - **Source material**: `docs/archive/some_more_features/` (large, used by tooling)

### Legacy compatibility

- `audio_features/`: import/CLI shims so older paths keep working.
- `audio_samples/`: pointer only (real samples live in `data/samples/`).

### Old → new mapping (high-signal)

- `audio_features/features.py` → `voice_audio/extraction/extract.py`
- `audio_features/dsp.py` → `voice_audio/core/dsp.py`
- `audio_features/wav_io.py` → `voice_audio/core/wav_io.py`
- `audio_features/diarization.py` → `voice_audio/diarization/baseline.py`
- `audio_features/pyannote_diarization.py` → `voice_audio/diarization/pyannote.py`
- `audio_features/interpreter.py` → `voice_audio/interpretation/rules.py`
- `audio_features/spec.py` → `voice_audio/spec/feature_spec.py`
- `audio_features/generate_docs.py` → `voice_audio/spec/generate_docs.py`
- `audio_samples/*.wav` → `data/samples/<sample_id>/audio/*.wav`
- `generated/*.interpretation*` → `data/samples/<sample_id>/interpreted/`

