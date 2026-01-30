# voice_audio

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Non-ML audio feature extraction** using DSP and heuristics, with optional speaker diarization and rule-based interpretation. Designed for analyzing voice recordings (e.g., 911 calls, customer service calls) to extract acoustic features and generate human-readable insights.

## Features

- **DSP-based feature extraction** - Zero-crossing rate, RMS energy, spectral features, MFCCs, pitch tracking, and more
- **Voice quality metrics** - Jitter, shimmer, harmonic-to-noise ratio (HNR), formant estimation
- **Speaker diarization** - Lightweight MFCC + k-means baseline, or optional ML-based pyannote.audio
- **Rule-based interpretation** - Convert acoustic features into actionable findings
- **Web UI** - Interactive visualization with waveforms, charts, and findings panel
- **No ML dependencies required** - Core functionality uses only NumPy

## Quick Start

### 1. Install

```bash
# Clone and install
git clone https://github.com/your-org/voice_audio.git
cd voice_audio

python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 2. Extract Features

```bash
# Using CLI command
voice-audio-extract --input audio.wav --output features.jsonl

# Or as Python module
python3 -m voice_audio.cli.extract --input audio.wav --output features.jsonl
```

### 3. Interpret Features

```bash
# Generate a human-readable report
voice-audio-interpret --input features.jsonl --out-md report.md --out-json findings.json
```

### 4. Use as Library

```python
from voice_audio.extraction.extract import ExtractConfig, extract_non_ml_features
from voice_audio.interpretation.rules import interpret_features

# Extract features
features = extract_non_ml_features("audio.wav")

# Interpret features
findings = interpret_features(features)
for f in findings:
    print(f"{f.severity}: {f.title}")
```

## Installation Options

```bash
# Core only (numpy)
pip install -e .

# With ML diarization (pyannote.audio + PyTorch)
pip install -e ".[pyannote]"

# With web application (FastAPI)
pip install -e ".[webapp]"

# Development tools (pytest, ruff, mypy)
pip install -e ".[dev]"

# Everything
pip install -e ".[all]"
```

## Web Application

The project includes a web UI for interactive audio analysis.

![voice_audio Web UI](docs/images/webapp-ui.png)

```bash
# Install webapp dependencies
pip install -e ".[webapp]"
cd webapp/frontend && npm install && cd ../..

# Start the application
./scripts/webapp_start.sh

# Open http://localhost:5173 in your browser
```

See [webapp/README.md](webapp/README.md) for details.

## Documentation

| Document | Description |
|----------|-------------|
| [Getting Started](docs/getting-started.md) | Prerequisites, installation, first steps |
| [User Guide](docs/user-guide.md) | CLI reference, library usage, configuration |
| [API Reference](docs/api-reference.md) | Module and function documentation |
| [Architecture](docs/architecture.md) | System design, data flow, module map |
| [Glossary](docs/glossary.md) | Standardized terminology |
| [Feature Spec](docs/generated/non_ml_wav_feature_spec.md) | Complete feature definitions (auto-generated) |

## Project Structure

```
voice_audio/
├── voice_audio/           # Main Python package
│   ├── cli/               # Command-line interfaces
│   ├── core/              # DSP primitives, WAV I/O
│   ├── diarization/       # Speaker diarization
│   ├── extraction/        # Feature extraction
│   ├── interpretation/    # Rule-based interpretation
│   ├── spec/              # Feature specifications
│   └── utils/             # Shared utilities
├── webapp/                # Web application
│   ├── backend/           # FastAPI server
│   └── frontend/          # React + Vite UI
├── data/samples/          # Sample audio files
├── audio_generation/      # Scripts to generate test audio
├── docs/                  # Documentation
└── audio_features/        # Legacy compatibility shims
```

## Example Output

### Extracted Features (nested JSON)
```json
{
  "metadata": {
    "path": "911_call.wav",
    "duration_seconds": 180.0,
    "sample_rate": 8000
  },
  "spectral": {
    "centroid": {"mean": 1245.3, "std": 312.7},
    "flatness": {"mean": 0.15, "std": 0.08}
  },
  "pitch": {
    "hz": {"mean": 185.2, "std": 42.1},
    "vibrato_frequency_hz": 5.2
  }
}
```

### Interpreted Findings
```markdown
## HIGH: Elevated Stress Indicators
**Evidence:** pitch_hz_std=42.1, jitter=0.023, shimmer=0.089
**Interpretation:** Voice shows acoustic markers consistent with elevated stress or emotional arousal.
```

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

```bash
# Setup development environment
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
ruff check .

# Run type checking
mypy voice_audio/
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- DSP algorithms inspired by librosa and speech processing literature
- Optional ML diarization powered by [pyannote.audio](https://github.com/pyannote/pyannote-audio)