# Getting Started

This guide walks you through setting up voice_audio and running your first audio analysis.

## Prerequisites

### Required

- **Python 3.10 or higher**
  ```bash
  python3 --version  # Should show 3.10+
  ```

- **pip** (Python package manager)
  ```bash
  pip --version
  ```

### Optional

- **Node.js 18+** (for web application frontend)
  ```bash
  node --version  # Should show 18+
  npm --version
  ```

- **Hugging Face account** (for ML diarization with gated models)
  - Create account at https://huggingface.co
  - Accept model terms for pyannote diarization models

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-org/voice_audio.git
cd voice_audio
```

### Step 2: Create Virtual Environment

We strongly recommend using a virtual environment to avoid dependency conflicts.

```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
# On macOS/Linux:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate
```

### Step 3: Install the Package

Choose the installation option that fits your needs:

```bash
# Core functionality only (recommended for getting started)
pip install -e .

# With development tools (for contributors)
pip install -e ".[dev]"

# With web application
pip install -e ".[webapp]"

# With ML diarization (requires PyTorch, ~2GB download)
pip install -e ".[pyannote]"

# Everything
pip install -e ".[all]"
```

### Step 4: Verify Installation

```bash
# Check CLI is available
voice-audio-extract --help

# Check Python import works
python3 -c "import voice_audio; print('Installation successful!')"
```

## Your First Analysis

### Option A: Using a Sample File

The repository includes sample audio files for testing:

```bash
# Extract features from a sample 911 call
voice-audio-extract \
  --input data/samples/911_multi_scenario_180s/audio/911_multi_scenario_180s.wav \
  --output my_first_features.jsonl

# Interpret the features
voice-audio-interpret \
  --input my_first_features.jsonl \
  --out-md my_first_report.md \
  --out-json my_first_findings.json

# View the report
cat my_first_report.md
```

### Option B: Using Your Own Audio

```bash
# Extract features from your WAV file
voice-audio-extract --input /path/to/your/audio.wav --output features.jsonl

# Generate interpretation report
voice-audio-interpret --input features.jsonl --out-md report.md
```

**Supported formats:**
- 16-bit PCM WAV files
- Mono or stereo (stereo is automatically downmixed to mono)
- Any sample rate (8kHz telephony audio works well)

### Option C: Using Python API

```python
from voice_audio.extraction.extract import extract_non_ml_features
from voice_audio.interpretation.rules import interpret_features, findings_to_markdown

# Extract features
features = extract_non_ml_features("path/to/audio.wav")

# Print some key metrics
print(f"Duration: {features['metadata']['duration_seconds']:.1f}s")
print(f"Sample rate: {features['metadata']['sample_rate']} Hz")

# Interpret and display findings
findings = interpret_features(features)
print(findings_to_markdown(findings))
```

## Setting Up the Web Application

The web UI provides interactive visualization of your audio analysis.

### Step 1: Install Dependencies

```bash
# Install Python backend dependencies
pip install -e ".[webapp]"

# Install Node.js frontend dependencies
cd webapp/frontend
npm install
cd ../..
```

### Step 2: Start the Application

**Option A: Using start script (recommended)**

```bash
# Make scripts executable (first time only)
chmod +x scripts/webapp_start.sh scripts/webapp_stop.sh

# Start both backend and frontend
./scripts/webapp_start.sh

# Stop when done
./scripts/webapp_stop.sh
```

**Option B: Manual start**

```bash
# Terminal 1: Start backend
cd voice_audio  # repo root
source .venv/bin/activate
uvicorn webapp.backend.main:app --reload --port 8000

# Terminal 2: Start frontend
cd voice_audio/webapp/frontend
npm run dev
```

### Step 3: Open the UI

Open your browser to: **http://localhost:5173**

You can:
1. Drag and drop a WAV file onto the dropzone
2. View the waveform visualization
3. Explore extracted features in the JSON viewer
4. Review interpreted findings with severity indicators

## Enabling ML Diarization (Optional)

For more accurate speaker diarization using pre-trained models:

### Step 1: Install PyTorch and pyannote

```bash
pip install -e ".[pyannote]"
```

### Step 2: Get Hugging Face Token

1. Go to https://huggingface.co/settings/tokens
2. Create a new token with "Read" access
3. Accept the terms for the diarization model:
   - Visit https://huggingface.co/pyannote/speaker-diarization-3.1
   - Click "Agree and access repository"

### Step 3: Set Environment Variable

```bash
export HUGGINGFACE_TOKEN="hf_your_token_here"
```

### Step 4: Run with ML Diarization

```bash
voice-audio-extract \
  --input audio.wav \
  --output features.jsonl \
  --include-pyannote-diarization \
  --include-pyannote-diarization-trajectory
```

## Generating Test Audio

If you don't have audio files to test with, generate synthetic samples:

```bash
# Generate a 3-minute multi-scenario 911 call simulation
python3 audio_generation/911/make_911_multi_scenario_180s_wav.py

# The file will be created at:
# data/samples/911_multi_scenario_180s/audio/911_multi_scenario_180s.wav
```

## Common Issues

### "No module named 'numpy'"

Ensure you've activated your virtual environment:
```bash
source .venv/bin/activate
pip install -e .
```

### "externally-managed-environment" error

This occurs on modern macOS/Linux with system Python. Always use a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### "WAV file not supported" 

voice_audio only supports 16-bit PCM WAV files. Convert your audio using ffmpeg:
```bash
ffmpeg -i input.mp3 -acodec pcm_s16le -ar 8000 output.wav
```

### Web UI not loading

1. Check backend is running: `curl http://localhost:8000/api/health`
2. Check frontend logs in `logs/webapp_frontend.log`
3. Ensure ports 8000 and 5173 are not in use

## Next Steps

- Read the [User Guide](user-guide.md) for detailed CLI and library usage
- Explore the [API Reference](api-reference.md) for programmatic access
- Check [Architecture](architecture.md) to understand how modules connect
- Review [Feature Spec](generated/non_ml_wav_feature_spec.md) for all available features

## Getting Help

- Check existing [documentation](README.md)
- Search or open [GitHub Issues](https://github.com/your-org/voice_audio/issues)
- Review the [Glossary](glossary.md) for terminology
