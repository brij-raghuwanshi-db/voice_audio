## Voice Audio: Architecture & Module Map

This document explains the **module architecture**, **runtime data flow**, and the project’s **tracks** (time-indexed signals) based on the code under `voice_audio/`.

See also:
- `docs/glossary.md` for standardized terms used across the repo.
- `docs/system_architecture.md` for deployment context (Databricks-centric summary).

### What this repo does (in one sentence)

It extracts **non-ML DSP + heuristic** features from PCM 16-bit WAV files (optionally adds diarization), then runs a **rule-based interpreter** to generate human-readable findings.

---

## High-level pipeline (end-to-end)

```mermaid
flowchart LR
  %% Entry points
  A[voice_audio/cli/extract.py<br/>ExtractConfig + JSONL writer] -->|calls| B[voice_audio/extraction/extract.py<br/>extract_non_ml_features()]
  I[voice_audio/cli/interpret.py<br/>Report writer] -->|calls| J[voice_audio/interpretation/rules.py<br/>interpret_features()]

  %% IO
  B -->|read WAV| C[voice_audio/core/wav_io.py<br/>read_wav_pcm16()]
  C -->|WavInfo + mono y[n]| B

  %% Core DSP
  B --> D[voice_audio/core/dsp.py<br/>frame_signal()]
  D -->|frames[t,n]| B
  B --> E[voice_audio/core/dsp.py<br/>stft_mag_power()]
  E -->|STFT mag/power| B
  B --> F[voice_audio/core/dsp.py<br/>mfcc() + delta()] 
  F -->|MFCC tracks| B
  B --> G[voice_audio/core/dsp.py<br/>pitch_autocorr() + hnr_from_pitch()]
  G -->|pitch/voicing tracks| B

  %% Optional diarization
  B -->|optional| H[voice_audio/diarization/baseline.py<br/>diarize_mfcc_kmeans()]
  B -->|optional ML| P[voice_audio/diarization/pyannote.py<br/>diarize_with_pyannote()]

  %% Outputs
  B -->|JSON row (features + tracks)| O[(features.jsonl)]
  O -->|first row| J
  J -->|Markdown/JSON findings| R[(interpretation.md / .json)]

  %% "Tracks" highlights
  subgraph T[Tracks (time-indexed)]
    T1[waveform y[n]] --- T2[frames[t,n]]
    T2 --- T3[frame-level tracks<br/>rms[t], zcr[t], energy[t], flux[t], f0[t], ...]
    T3 --- T4[optional exported trajectories<br/>pitch_contour_trajectory[k], energy_contour_trajectory[k]]
    T3 --- T5[optional speaker tracks<br/>diarization_segments + diarization_speaker_trajectory[k]<br/>or pyannote segments + trajectory]
  end
  C -.produces.-> T1
  D -.produces.-> T2
  B -.derives.-> T3
  B -.exports (optional).-> T4
  H -.exports (optional).-> T5
  P -.exports (optional).-> T5
```

---

## Module architecture (what lives where)

### `voice_audio/cli/extract.py` (entrypoint: extraction)

- **Role**: CLI wrapper around `extract_non_ml_features()`.
- **Inputs**: WAV file or directory (`--input`), output path (`--output`).
- **Outputs**: **JSONL** (one JSON object per WAV).
- **Key toggles**:
  - `--include-trajectories`: exports a downsampled pitch and energy track.
  - `--include-diarization`: exports baseline MFCC+kmeans diarization fields.
  - `--include-diarization-trajectory`: exports a downsampled speaker-id track aligned to `trajectory_hz`.
  - `--include-pyannote-diarization`: exports ML diarization fields (requires `pyannote.audio` + token for gated models).
  - `--include-pyannote-diarization-trajectory`: exports a fixed-rate speaker label track.

### `voice_audio/extraction/extract.py` (core orchestrator)

- **Role**: Single “orchestration” function `extract_non_ml_features()` that:
  - Reads WAV → frames it → computes multiple feature families → aggregates most as stats
  - Optionally computes/export diarization and trajectories
  - Writes a single JSON-friendly dict (NaN/Inf cleaned by `dumps_json()`).
- **Dependencies**:
  - `voice_audio/core/wav_io.py` for IO
  - `voice_audio/core/dsp.py` for signal processing primitives
  - `voice_audio/diarization/baseline.py` baseline diarization
  - `voice_audio/diarization/pyannote.py` optional ML diarization wrapper

### `voice_audio/core/wav_io.py` (WAV IO contract)

- **Role**: `read_wav_pcm16()` reads WAV via stdlib `wave`.
- **Important behavior**:
  - **Only 16-bit PCM** supported.
  - **Mono or stereo only**; stereo is **downmixed to mono** by averaging channels.
  - Returns `(WavInfo, y)` where `y` is `float32` in \([-1, 1]\).

### `voice_audio/core/dsp.py` (DSP primitives / track generators)

- **Role**: Implements all non-ML signal processing used by the extractor, including:
  - Framing: `frame_signal()`
  - STFT: `stft_mag_power()`
  - Time domain: `zcr()`, `rms()`, `energy()`
  - Spectral: `spectral_centroid()`, `spectral_bandwidth()`, `spectral_rolloff()`, `spectral_flatness()`, `spectral_flux()`, `spectral_entropy()`, `spectral_crest()`, `spectral_slope()`, `spectral_contrast()`
  - Mel/MFCC: `mel_filterbank()`, `mfcc()`, `delta()`
  - Pitch/voicing: `pitch_autocorr()`, `hnr_from_pitch()`
  - Environment/shape: `echo_score()`, distribution stats, LPC/formants (`formants_lpc()`)

### `voice_audio/diarization/baseline.py` (baseline diarization, non-ML)

- **Role**: A very lightweight diarizer:
  - Uses a heuristic VAD mask (`speech_mask`) from RMS thresholding (provided by `features.py`)
  - Clusters MFCCs with k-means (minimal implementation)
  - Smooths and merges short segments
  - Emits speaker segments + per-frame labels (single label per frame, no overlap)

### `voice_audio/diarization/pyannote.py` (optional ML diarization)

- **Role**: Thin adapter around pyannote pipelines:
  - `diarize_with_pyannote()` returns segments and speaker time ratios
  - `result_to_feature_fields()` converts results into the same “feature row” shape used by this repo
  - `segments_to_trajectory()` optionally builds a **fixed-rate speaker trajectory** at `trajectory_hz`

### `voice_audio/cli/interpret.py` (entrypoint: interpretation)

- **Role**: Loads one extracted feature row (JSON or first row of JSONL), runs interpreter, writes:
  - Markdown report (`--out-md`)
  - JSON findings (`--out-json`)

### `voice_audio/interpretation/rules.py` (rule-based interpretation)

- **Role**: Converts a feature row into a list of `Finding` objects.
- **Key behaviors**:
  - Computes **urgency/triage** and **stress/emotion proxies** from acoustic-only features
  - Summarizes diarization if present (prefers pyannote fields if enabled)
  - If a diarization trajectory + energy/pitch trajectories are present, produces **per-speaker acoustic proxy** stats

### `voice_audio/spec/feature_spec.py` + `voice_audio/spec/generate_docs.py` (documentation source of truth)

- **Role**:
  - `feature_spec.py`: canonical list of feature definitions (`non_ml_feature_defs()`), plus ML-only fields to defer.
  - `generate_docs.py`: writes `docs/generated/non_ml_wav_feature_spec.md` and `docs/generated/non_ml_wav_feature_schema.md` from that spec.

---

## Data contracts

### Extraction output: “feature row” (JSON object)

The extractor emits a single JSON object per WAV (written as JSONL). The canonical list of keys is generated into:

- `docs/generated/non_ml_wav_feature_spec.md` (detailed narrative)
- `docs/generated/non_ml_wav_feature_schema.md` (tabular schema)

### Interpretation output: “findings”

The interpreter emits a list of `Finding` objects, then `cli_interpret.py` optionally renders:

- Markdown report (human-readable)
- JSON list with `{key, severity, title, evidence, interpretation}`

---

## Tracks (time-indexed signals) — “showcase”

In this repo, a **track** means an array indexed over time (or time×frequency). Many tracks are computed internally, but only a few are exported because they can be large.

### Step-by-step coverage checklist (what this doc covers)

- **All modules in `voice_audio/`**:
  - `voice_audio/cli/extract.py`, `voice_audio/cli/interpret.py`
  - `voice_audio/extraction/extract.py`
  - `voice_audio/core/wav_io.py`, `voice_audio/core/dsp.py`
  - `voice_audio/diarization/baseline.py`, `voice_audio/diarization/pyannote.py`
  - `voice_audio/interpretation/rules.py`
  - `voice_audio/spec/feature_spec.py`, `voice_audio/spec/generate_docs.py`
- **All entrypoints + artifacts**:
  - Extraction → JSONL feature rows
  - Interpretation → Markdown/JSON findings
  - Doc generation → schema/spec markdown
- **All track families present in code**:
  - Sample-level waveform
  - Frame-level tracks (time-domain, spectral, mel/MFCC, pitch/voicing)
  - Optional exported trajectories (pitch/energy)
  - Optional speaker tracks (baseline and pyannote: segments + optional trajectories)
- **Track→feature aggregation patterns**:
  - Scalar stats keys (`*_mean/std/min/max`)
  - Vector expansions (e.g. `mfcc_{i}_{stat}`)
  - Multi-band expansions (e.g. `spectral_contrast_{band}_{stat}`)
- **Interpreter usage**:
  - Which extracted fields drive triage/stress/background/quality findings
  - How diarization + trajectories are combined for per-speaker acoustic proxy summaries

### Track coordinate systems

- **Sample time**:
  - waveform: `y[n]` at `sample_rate` Hz
- **Frame time** (short-time analysis):
  - frame length: `frame_length_sec` (default 25 ms)
  - hop length: `hop_length_sec` (default 10 ms)
  - frame rate: \(frame\_rate\_hz = sample\_rate / hop\_length\_samples\)
- **Trajectory time** (export-friendly downsample):
  - `trajectory_hz` (default 10 Hz)
  - `step = round(frame_rate_hz / trajectory_hz)` in `features.py`

### Core tracks (always computed internally)

- **Waveform track**
  - `y[n]`: mono float32 in \([-1, 1]\) from `wav_io.read_wav_pcm16()`

- **Frame track**
  - `frames[t, n]`: from `dsp.frame_signal(y, frame_length, hop_length)`

- **Time-domain per-frame tracks**
  - `zcr[t]`: zero crossing rate (`dsp.zcr(frames)`)
  - `rms[t]`: RMS energy (`dsp.rms(frames)`)
  - `energy[t]`: sum-of-squares energy (`dsp.energy(frames)`)
  - `r_db[t]`: RMS converted to dB relative to max RMS (used for silence/VAD)
  - `is_sil[t]`: silence mask (`r_db < silence_db_threshold`)

- **Spectral time×frequency tracks**
  - `mag[t, f]`, `power[t, f]`: STFT magnitude/power (`dsp.stft_mag_power()`)

- **Spectral per-frame tracks** (derived from STFT)
  - `centroid[t]`, `bandwidth[t]`, `rolloff[t]`, `flatness[t]`, `flux[t]`
  - plus: `entropy[t]`, `crest[t]`, `slope[t]`, `contrast[t, band]`

- **Mel / MFCC tracks**
  - `mel_db[t, m]`: log-mel energies (returned by `dsp.mfcc()`)
  - `mfcc[t, c]`: MFCC coefficients
  - `mfcc_delta[t, c]`, `mfcc_delta2[t, c]`: temporal derivatives

- **Pitch/voicing tracks**
  - `f0[t]`: pitch (Hz) with NaNs for unvoiced (`dsp.pitch_autocorr()`)
  - `voiced_prob[t]`: heuristic voicing confidence
  - `hnr[t]`: harmonic-to-noise ratio (dB) (`dsp.hnr_from_pitch()`)

- **Onset / rhythm tracks**
  - `onset_env[t]`: onset envelope (uses spectral flux as proxy)
  - `onsets`: peak indices on `onset_env`

### Exported tracks (optional, “large payload”)

These only appear when enabled via CLI flags / config:

- **Trajectory alignment (how “k” lines up across exports)**

```mermaid
flowchart TB
  A[waveform y[n]] --> B[frames[t,n]]
  B --> C[frame tracks<br/>rms[t], f0[t], flux[t], ...]

  C --> D[pitch_contour_trajectory[k]<br/>downsampled to trajectory_hz]
  C --> E[energy_contour_trajectory[k]<br/>downsampled to trajectory_hz]

  C --> F[diarization_speaker_trajectory[k]<br/>(baseline, int speaker index or null)]
  A --> G[pyannote_diarization_segments[]]
  G --> H[pyannote_diarization_speaker_trajectory[k]<br/>(pyannote, string speaker_id or null)]
```

- **Energy trajectory**: `energy_contour_trajectory[k]`
  - Derived from RMS (not raw `energy[t]`), downsampled to `trajectory_hz`.
  - Export key: `energy_contour_trajectory` (list of float/null)

- **Pitch trajectory**: `pitch_contour_trajectory[k]`
  - Derived from `f0[t]`, downsampled to `trajectory_hz`.
  - Export key: `pitch_contour_trajectory` (list of float/null)

- **Baseline diarization speaker track**: `diarization_speaker_trajectory[k]`
  - Export key: `diarization_speaker_trajectory` (list of int/null; int is speaker index)
  - Alignment: uses the same downsampling step as pitch/energy trajectories (when enabled together)

- **Baseline diarization segment track**: `diarization_segments[]`
  - Export key: `diarization_segments` (list of `{speaker_id,start_sec,end_sec,duration_sec}`)

- **Pyannote diarization segment track**: `pyannote_diarization_segments[]`
  - Export key: `pyannote_diarization_segments` (list of `{speaker_id,start_sec,end_sec,duration_sec}`)

- **Pyannote diarization speaker trajectory**: `pyannote_diarization_speaker_trajectory[k]`
  - Export key: `pyannote_diarization_speaker_trajectory` (list of string speaker IDs / null)
  - Alignment: fixed-rate at `trajectory_hz`, length \(\approx duration\_sec \times trajectory\_hz\)

### Track-to-feature aggregation (how tracks become scalar features)

Most outputs are **summary stats** computed from a track:

- `*_mean`, `*_std`, `*_min`, `*_max` come from `_flatten_stats()` / `_flatten_vector_stats()`
- Vector tracks like MFCC produce keys like `mfcc_1_mean ... mfcc_13_max`
- Multi-band tracks like spectral contrast produce `spectral_contrast_1_mean ... spectral_contrast_6_max`

---

## “How modules connect” (dependency view)

```mermaid
flowchart TB
  subgraph EntryPoints
    CE[voice_audio/cli/extract.py]
    CI[voice_audio/cli/interpret.py]
  end

  subgraph CoreLibrary[voice_audio package]
    F[extraction/extract.py]
    W[core/wav_io.py]
    D[core/dsp.py]
    S[spec/feature_spec.py]
    G[spec/generate_docs.py]
    R[interpretation/rules.py]
    DIAR[diarization/baseline.py]
    PYA[diarization/pyannote.py]
  end

  CE --> F
  CI --> R
  F --> W
  F --> D
  F --> DIAR
  F --> PYA
  R --> F
  G --> S
```

---

## Practical “where to look” guide

- **Add/modify features**: `voice_audio/extraction/extract.py` + update definitions in `voice_audio/spec/feature_spec.py`
- **Add new DSP primitive**: `voice_audio/core/dsp.py`
- **Change diarization baseline behavior**: `voice_audio/diarization/baseline.py`
- **Change interpretation rules**: `voice_audio/interpretation/rules.py`
- **Regenerate schema/spec docs**: run `python3 -m voice_audio.spec.generate_docs`


