# User Guide

This guide covers detailed usage of voice_audio's CLI commands and Python library.

## Table of Contents

- [CLI Reference](#cli-reference)
  - [voice-audio-extract](#voice-audio-extract)
  - [voice-audio-interpret](#voice-audio-interpret)
- [Python Library](#python-library)
  - [Feature Extraction](#feature-extraction)
  - [Interpretation](#interpretation)
  - [Working with Results](#working-with-results)
- [Configuration](#configuration)
- [Output Formats](#output-formats)
- [Advanced Usage](#advanced-usage)

---

## CLI Reference

### voice-audio-extract

Extract acoustic features from WAV files.

#### Basic Usage

```bash
voice-audio-extract --input <wav_file_or_dir> --output <output.jsonl>
```

#### All Options

```bash
voice-audio-extract --help
```

| Option | Default | Description |
|--------|---------|-------------|
| `--input` | (required) | WAV file or directory to scan for `*.wav` files |
| `--output` | (required) | Output JSONL path |
| `--output-format` | `nested` | Output format: `nested`, `flat`, or `both` |
| `--include-audio-bytes` | false | Include base64-encoded audio (large) |
| `--include-trajectories` | false | Include pitch/energy time series (large) |
| `--trajectory-hz` | 10.0 | Trajectory sampling rate in Hz |
| `--frame-ms` | 25.0 | Frame length in milliseconds |
| `--hop-ms` | 10.0 | Hop length in milliseconds |
| `--n-fft` | 512 | FFT size |
| `--n-mels` | 40 | Number of mel bands |
| `--n-mfcc` | 13 | Number of MFCC coefficients |
| `--silence-db` | -40.0 | Silence threshold (dB relative to max RMS) |
| `--psap-location` | none | Optional metadata tag |
| `--meta` | none | Extra metadata as `key=value` (repeatable) |

#### Diarization Options

| Option | Default | Description |
|--------|---------|-------------|
| `--include-diarization` | false | Enable baseline MFCC + k-means diarization |
| `--diarization-speakers` | auto | Force number of speakers |
| `--diarization-max-speakers` | 4 | Max speakers when auto-detecting |
| `--diarization-min-seg-ms` | 400 | Minimum segment duration (ms) |
| `--include-diarization-trajectory` | false | Include per-frame speaker labels |

#### ML Diarization Options (pyannote)

| Option | Default | Description |
|--------|---------|-------------|
| `--include-pyannote-diarization` | false | Enable ML diarization |
| `--pyannote-model-id` | `pyannote/speaker-diarization-community-1` | Model identifier |
| `--pyannote-token-env` | `HUGGINGFACE_TOKEN` | Environment variable for auth token |
| `--include-pyannote-diarization-trajectory` | false | Include ML speaker trajectory |

#### Examples

```bash
# Basic extraction
voice-audio-extract --input call.wav --output features.jsonl

# Process entire directory
voice-audio-extract --input recordings/ --output all_features.jsonl

# Include trajectories for visualization
voice-audio-extract --input call.wav --output features.jsonl --include-trajectories

# Enable speaker diarization
voice-audio-extract --input call.wav --output features.jsonl \
  --include-diarization \
  --include-diarization-trajectory

# With ML diarization
export HUGGINGFACE_TOKEN="hf_..."
voice-audio-extract --input call.wav --output features.jsonl \
  --include-pyannote-diarization \
  --include-pyannote-diarization-trajectory

# Add custom metadata
voice-audio-extract --input call.wav --output features.jsonl \
  --psap-location "PSAP_WEST" \
  --meta "analyst=john" \
  --meta "case_id=12345"

# Flat output format (legacy)
voice-audio-extract --input call.wav --output features.jsonl --output-format flat
```

---

### voice-audio-interpret

Interpret extracted features and generate findings.

#### Basic Usage

```bash
voice-audio-interpret --input <features.jsonl> --out-md <report.md>
```

#### All Options

| Option | Default | Description |
|--------|---------|-------------|
| `--input` | (required) | Features JSON or JSONL file |
| `--out-md` | none | Write Markdown report to this path |
| `--out-json` | none | Write findings JSON to this path |
| `--include-all-features` | false | Append all feature values to findings |
| `--include-large-values` | false | Include trajectories in feature dump |

#### Examples

```bash
# Generate Markdown report
voice-audio-interpret --input features.jsonl --out-md report.md

# Generate both Markdown and JSON
voice-audio-interpret --input features.jsonl \
  --out-md report.md \
  --out-json findings.json

# Include all extracted features in output
voice-audio-interpret --input features.jsonl \
  --out-md report.md \
  --include-all-features

# Print to stdout (no file output)
voice-audio-interpret --input features.jsonl
```

---

## Python Library

### Feature Extraction

#### Basic Extraction

```python
from voice_audio.extraction.extract import extract_non_ml_features

# Extract with default configuration
features = extract_non_ml_features("audio.wav")

# Access nested structure
print(f"Duration: {features['metadata']['duration_seconds']:.1f}s")
print(f"Pitch mean: {features['pitch']['hz']['mean']:.1f} Hz")
print(f"Voice activity: {features['vad']['voice_activity_ratio']:.1%}")
```

#### Custom Configuration

```python
from voice_audio.extraction.extract import ExtractConfig, extract_non_ml_features

config = ExtractConfig(
    # Frame parameters
    frame_length_sec=0.025,      # 25ms frames
    hop_length_sec=0.010,        # 10ms hop
    n_fft=512,
    n_mels=40,
    n_mfcc=13,
    
    # VAD
    silence_db_threshold=-40.0,
    
    # Trajectories (time series data)
    include_trajectories=True,
    trajectory_hz=10.0,
    
    # Diarization
    include_diarization=True,
    diarization_max_speakers=4,
    diarization_min_segment_sec=0.4,
    include_diarization_trajectory=True,
    
    # Output format
    output_format="nested",  # "flat", "nested", or "both"
)

features = extract_non_ml_features("audio.wav", cfg=config)
```

#### With Extra Metadata

```python
features = extract_non_ml_features(
    "audio.wav",
    cfg=config,
    extra_metadata={
        "psap_location": "PSAP_CENTRAL",
        "call_id": "ABC123",
        "analyst": "jane_doe",
    }
)
```

#### Processing Multiple Files

```python
from pathlib import Path
from voice_audio.extraction.extract import extract_non_ml_features, dumps_json

wav_dir = Path("recordings/")
output_path = Path("features.jsonl")

with output_path.open("w") as f:
    for wav_file in wav_dir.glob("*.wav"):
        try:
            features = extract_non_ml_features(str(wav_file))
            f.write(dumps_json(features) + "\n")
            print(f"Processed: {wav_file.name}")
        except Exception as e:
            print(f"Error processing {wav_file.name}: {e}")
```

### Interpretation

#### Basic Interpretation

```python
from voice_audio.interpretation.rules import interpret_features, findings_to_markdown

features = extract_non_ml_features("audio.wav")
findings = interpret_features(features)

# Print findings
for finding in findings:
    print(f"[{finding.severity}] {finding.title}")
    print(f"  Evidence: {finding.evidence}")
    print(f"  Interpretation: {finding.interpretation}")
    print()

# Generate Markdown report
markdown = findings_to_markdown(findings)
print(markdown)
```

#### Finding Object Structure

```python
@dataclass
class Finding:
    key: str           # Unique identifier (e.g., "stress_elevated")
    severity: str      # "HIGH", "MEDIUM", "LOW", "INFO"
    title: str         # Human-readable title
    evidence: str      # Supporting data
    interpretation: str # What it means
```

#### Saving Results

```python
import json

findings = interpret_features(features)

# Save as JSON
findings_data = [
    {
        "key": f.key,
        "severity": f.severity,
        "title": f.title,
        "evidence": f.evidence,
        "interpretation": f.interpretation,
    }
    for f in findings
]

with open("findings.json", "w") as f:
    json.dump(findings_data, f, indent=2)

# Save Markdown report
with open("report.md", "w") as f:
    f.write(findings_to_markdown(findings))
```

### Working with Results

#### Accessing Feature Groups

```python
features = extract_non_ml_features("audio.wav")

# Metadata
print(features["metadata"]["path"])
print(features["metadata"]["duration_seconds"])
print(features["metadata"]["sample_rate"])

# Spectral features
print(features["spectral"]["centroid"]["mean"])
print(features["spectral"]["flatness"]["mean"])
print(features["spectral"]["mfcc"]["mfcc_1"]["mean"])

# Pitch and voice quality
print(features["pitch"]["hz"]["mean"])
print(features["voice_quality"]["jitter"])
print(features["voice_quality"]["shimmer"])
print(features["voice_quality"]["hnr_db"]["mean"])

# VAD and timing
print(features["vad"]["voice_activity_ratio"])
print(features["vad"]["silence_duration_ratio"])
print(features["timing"]["speaking_duration"])
print(features["timing"]["pause_count"])

# Diarization (if enabled)
if features.get("diarization", {}).get("enabled"):
    print(features["diarization"]["num_speakers_est"])
    print(features["diarization"]["segments"])
```

#### Working with Trajectories

```python
config = ExtractConfig(include_trajectories=True, trajectory_hz=10.0)
features = extract_non_ml_features("audio.wav", cfg=config)

# Get pitch trajectory (10 values per second)
pitch_traj = features["trajectories"]["pitch_contour"]  # List of float or None
energy_traj = features["trajectories"]["energy_contour"]  # List of float or None

# Plot with matplotlib
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 6))

# Time axis
time = [i / 10.0 for i in range(len(pitch_traj))]

# Pitch contour
ax1.plot(time, pitch_traj, 'b-', linewidth=0.5)
ax1.set_ylabel('Pitch (Hz)')
ax1.set_title('Pitch Contour')

# Energy contour
ax2.plot(time, energy_traj, 'r-', linewidth=0.5)
ax2.set_ylabel('RMS Energy')
ax2.set_xlabel('Time (seconds)')

plt.tight_layout()
plt.savefig('trajectories.png')
```

---

## Configuration

### ExtractConfig Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `frame_length_sec` | float | 0.025 | Frame length in seconds |
| `hop_length_sec` | float | 0.010 | Hop length in seconds |
| `n_fft` | int | 512 | FFT size |
| `n_mels` | int | 40 | Number of mel filterbank bands |
| `n_mfcc` | int | 13 | Number of MFCC coefficients |
| `silence_db_threshold` | float | -40.0 | Silence threshold (dB) |
| `include_audio_bytes_base64` | bool | False | Include raw audio bytes |
| `include_trajectories` | bool | False | Include time series data |
| `trajectory_hz` | float | 10.0 | Trajectory sampling rate |
| `include_diarization` | bool | False | Enable baseline diarization |
| `diarization_max_speakers` | int | 4 | Max speakers to detect |
| `diarization_num_speakers` | int | None | Force speaker count |
| `diarization_min_segment_sec` | float | 0.4 | Minimum segment duration |
| `include_diarization_trajectory` | bool | False | Per-frame speaker labels |
| `include_pyannote_diarization` | bool | False | Enable ML diarization |
| `pyannote_model_id` | str | "pyannote/speaker-diarization-community-1" | Model ID |
| `output_format` | str | "nested" | Output structure |

---

## Output Formats

### Nested Format (default)

Organized hierarchically by feature category:

```json
{
  "metadata": {
    "path": "audio.wav",
    "duration_seconds": 60.0,
    "sample_rate": 8000
  },
  "spectral": {
    "centroid": {"mean": 1234.5, "std": 200.1, "min": 500.0, "max": 2000.0}
  },
  "pitch": {
    "hz": {"mean": 150.0, "std": 30.0}
  }
}
```

### Flat Format (legacy)

All features at top level with descriptive key names:

```json
{
  "path": "audio.wav",
  "duration_seconds": 60.0,
  "sample_rate": 8000,
  "spectral_centroid_hz_mean": 1234.5,
  "spectral_centroid_hz_std": 200.1,
  "pitch_hz_mean": 150.0,
  "pitch_hz_std": 30.0
}
```

### Both Format

Includes nested structure with `_flat` key containing flat version:

```json
{
  "metadata": {...},
  "spectral": {...},
  "_flat": {
    "path": "audio.wav",
    "spectral_centroid_hz_mean": 1234.5
  }
}
```

---

## Advanced Usage

### Custom Interpretation Rules

Extend the interpreter with custom rules:

```python
from voice_audio.interpretation.rules import Finding, interpret_features

def my_custom_analysis(features):
    findings = interpret_features(features)
    
    # Add custom finding
    pitch_mean = features.get("pitch", {}).get("hz", {}).get("mean")
    if pitch_mean and pitch_mean > 200:
        findings.append(Finding(
            key="custom_high_pitch",
            severity="INFO",
            title="High Average Pitch Detected",
            evidence=f"pitch_hz_mean={pitch_mean:.1f}",
            interpretation="Speaker may be female or child, or speaking with elevated pitch."
        ))
    
    return findings
```

### Batch Processing with Progress

```python
from pathlib import Path
from tqdm import tqdm
from voice_audio.extraction.extract import extract_non_ml_features, dumps_json

wav_files = list(Path("recordings/").glob("**/*.wav"))

with open("features.jsonl", "w") as f:
    for wav_file in tqdm(wav_files, desc="Extracting features"):
        try:
            features = extract_non_ml_features(str(wav_file))
            f.write(dumps_json(features) + "\n")
        except Exception as e:
            # Log error but continue
            error_row = {"path": str(wav_file), "error": str(e)}
            f.write(dumps_json(error_row) + "\n")
```

### Integration with Pandas

```python
import json
import pandas as pd
from voice_audio.utils.feature_nesting import flatten_feature_row_v2

# Load JSONL
with open("features.jsonl") as f:
    rows = [json.loads(line) for line in f]

# Flatten nested structure for tabular analysis
flat_rows = [flatten_feature_row_v2(row) for row in rows]

# Create DataFrame
df = pd.DataFrame(flat_rows)

# Analyze
print(df[["path", "duration_seconds", "pitch_hz_mean", "voice_activity_ratio"]].describe())
```

---

## See Also

- [API Reference](api-reference.md) - Detailed function documentation
- [Architecture](architecture.md) - System design and data flow
- [Feature Spec](generated/non_ml_wav_feature_spec.md) - Complete feature definitions
