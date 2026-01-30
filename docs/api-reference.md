# API Reference

This document provides detailed documentation for the voice_audio Python library.

## Table of Contents

- [Module Overview](#module-overview)
- [voice_audio.extraction](#voice_audioextraction)
- [voice_audio.interpretation](#voice_audiointerpretation)
- [voice_audio.core](#voice_audiocore)
- [voice_audio.diarization](#voice_audiodiarization)
- [voice_audio.spec](#voice_audiospec)
- [voice_audio.utils](#voice_audioutils)

---

## Module Overview

```
voice_audio/
├── extraction/          # Feature extraction from WAV files
│   └── extract.py       # Main extraction function and config
├── interpretation/      # Rule-based interpretation
│   └── rules.py         # Interpret features into findings
├── core/                # Low-level DSP and I/O
│   ├── dsp.py           # Signal processing primitives
│   └── wav_io.py        # WAV file reading
├── diarization/         # Speaker diarization
│   ├── baseline.py      # MFCC + k-means diarization
│   └── pyannote.py      # ML diarization wrapper
├── spec/                # Feature specifications
│   ├── feature_spec.py  # Feature definitions
│   └── generate_docs.py # Documentation generator
├── utils/               # Utilities
│   └── feature_nesting.py # JSON structure transformations
└── cli/                 # Command-line interfaces
    ├── extract.py       # voice-audio-extract
    └── interpret.py     # voice-audio-interpret
```

---

## voice_audio.extraction

### extract_non_ml_features

Main function to extract acoustic features from a WAV file.

```python
from voice_audio.extraction.extract import extract_non_ml_features

def extract_non_ml_features(
    wav_path: str,
    cfg: ExtractConfig | None = None,
    extra_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Extract non-ML (DSP/heuristic) features from a WAV file.
    
    Parameters
    ----------
    wav_path : str
        Path to the input WAV file (16-bit PCM, mono or stereo).
        
    cfg : ExtractConfig, optional
        Configuration object. Uses defaults if not provided.
        
    extra_metadata : dict, optional
        Additional key-value pairs to include in output.
    
    Returns
    -------
    dict
        Feature dictionary in nested or flat format (depending on cfg.output_format).
        
    Raises
    ------
    ValueError
        If the WAV file is not 16-bit PCM.
    FileNotFoundError
        If the WAV file does not exist.
        
    Examples
    --------
    >>> features = extract_non_ml_features("audio.wav")
    >>> print(features["metadata"]["duration_seconds"])
    60.0
    
    >>> cfg = ExtractConfig(include_trajectories=True)
    >>> features = extract_non_ml_features("audio.wav", cfg=cfg)
    """
```

### ExtractConfig

Configuration dataclass for feature extraction.

```python
from voice_audio.extraction.extract import ExtractConfig

@dataclass(frozen=True)
class ExtractConfig:
    # Frame parameters
    frame_length_sec: float = 0.025      # Frame length (default 25ms)
    hop_length_sec: float = 0.010        # Hop length (default 10ms)
    n_fft: int = 512                     # FFT size
    n_mels: int = 40                     # Mel filterbank bands
    n_mfcc: int = 13                     # MFCC coefficients
    
    # Silence/VAD
    silence_db_threshold: float = -40.0  # Silence threshold (dB rel to max)
    
    # Audio payload
    include_audio_bytes_base64: bool = False  # Include raw audio
    include_audio_checksum: bool = True       # SHA-256 checksum
    
    # Trajectories
    include_trajectories: bool = False   # Include time series
    trajectory_hz: float = 10.0          # Trajectory sample rate
    
    # Baseline diarization
    include_diarization: bool = False
    diarization_max_speakers: int = 4
    diarization_num_speakers: int | None = None  # Force K speakers
    diarization_min_segment_sec: float = 0.40
    include_diarization_trajectory: bool = False
    
    # ML diarization (pyannote)
    include_pyannote_diarization: bool = False
    pyannote_model_id: str = "pyannote/speaker-diarization-community-1"
    pyannote_use_auth_token_env: str = "HUGGINGFACE_TOKEN"
    include_pyannote_diarization_trajectory: bool = False
    
    # Output
    include_optional_keys_with_null: bool = True
    output_format: str = "nested"  # "flat" | "nested" | "both"
```

### dumps_json

JSON serializer that handles NaN/Inf values.

```python
from voice_audio.extraction.extract import dumps_json

def dumps_json(obj: dict[str, Any]) -> str:
    """
    Serialize dict to JSON, converting NaN/Inf to null.
    
    Parameters
    ----------
    obj : dict
        Dictionary to serialize.
        
    Returns
    -------
    str
        JSON string with NaN/Inf values replaced by null.
    """
```

---

## voice_audio.interpretation

### interpret_features

Convert extracted features into human-readable findings.

```python
from voice_audio.interpretation.rules import interpret_features

def interpret_features(
    feature_row: dict[str, Any],
    include_all_features: bool = False,
    include_large_values: bool = False,
) -> list[Finding]:
    """
    Interpret a feature row and generate findings.
    
    Parameters
    ----------
    feature_row : dict
        Extracted features (nested or flat format).
        
    include_all_features : bool, default False
        Append a finding with all feature values.
        
    include_large_values : bool, default False
        Include large arrays (trajectories) in feature dump.
    
    Returns
    -------
    list[Finding]
        List of Finding objects with interpretations.
        
    Examples
    --------
    >>> features = extract_non_ml_features("audio.wav")
    >>> findings = interpret_features(features)
    >>> for f in findings:
    ...     print(f"{f.severity}: {f.title}")
    """
```

### Finding

Dataclass representing an interpreted finding.

```python
from voice_audio.interpretation.rules import Finding

@dataclass
class Finding:
    key: str           # Unique identifier (e.g., "stress_elevated")
    severity: str      # "HIGH", "MEDIUM", "LOW", "INFO"
    title: str         # Human-readable title
    evidence: str      # Supporting feature values
    interpretation: str # Explanation of what it means
```

### findings_to_markdown

Convert findings to Markdown format.

```python
from voice_audio.interpretation.rules import findings_to_markdown

def findings_to_markdown(findings: list[Finding]) -> str:
    """
    Render findings as Markdown text.
    
    Parameters
    ----------
    findings : list[Finding]
        List of Finding objects.
        
    Returns
    -------
    str
        Markdown-formatted string.
    """
```

---

## voice_audio.core

### voice_audio.core.wav_io

#### read_wav_pcm16

Read a WAV file into memory.

```python
from voice_audio.core.wav_io import read_wav_pcm16, WavInfo

def read_wav_pcm16(path: str) -> tuple[WavInfo, np.ndarray]:
    """
    Read a 16-bit PCM WAV file.
    
    Parameters
    ----------
    path : str
        Path to WAV file.
        
    Returns
    -------
    tuple[WavInfo, np.ndarray]
        - WavInfo: Metadata about the file
        - np.ndarray: Audio samples as float32 in [-1, 1], shape (n_samples,)
        
    Notes
    -----
    - Only 16-bit PCM WAV is supported.
    - Stereo files are downmixed to mono by averaging channels.
    """

@dataclass(frozen=True)
class WavInfo:
    path: str              # File path
    sample_rate: int       # Sample rate in Hz
    channels: int          # Number of channels (1 or 2)
    sampwidth_bytes: int   # Sample width in bytes (2 for 16-bit)
    nframes: int           # Total number of frames
    duration_sec: float    # Duration in seconds
    bit_rate_bps: int      # Bit rate in bits per second
```

### voice_audio.core.dsp

Signal processing primitives. All functions operate on NumPy arrays.

#### Frame and Window Functions

```python
from voice_audio.core.dsp import frame_signal, hann_window

def frame_signal(y: np.ndarray, frame_length: int, hop_length: int) -> np.ndarray:
    """
    Split signal into overlapping frames.
    
    Returns shape (n_frames, frame_length) with zero-padding at end.
    """

def hann_window(n: int) -> np.ndarray:
    """Return Hann window of length n."""
```

#### Spectral Analysis

```python
from voice_audio.core.dsp import (
    stft_mag_power,
    StftResult,
    spectral_centroid,
    spectral_bandwidth,
    spectral_rolloff,
    spectral_flatness,
    spectral_flux,
    spectral_entropy,
    spectral_crest,
    spectral_slope,
    spectral_contrast,
)

def stft_mag_power(y, sr, n_fft, hop_length, win_length) -> StftResult:
    """
    Compute STFT magnitude and power spectra.
    
    Returns StftResult with freqs_hz, times_sec, mag, power arrays.
    """

def spectral_centroid(freqs: np.ndarray, mag: np.ndarray) -> np.ndarray:
    """Spectral centroid per frame (Hz)."""

def spectral_bandwidth(freqs, mag, centroid) -> np.ndarray:
    """Spectral bandwidth per frame (Hz)."""

def spectral_rolloff(freqs, power, roll_percent=0.85) -> np.ndarray:
    """Frequency below which roll_percent of spectral energy lies."""

def spectral_flatness(power) -> np.ndarray:
    """Spectral flatness (0=tonal, 1=noise-like)."""

def spectral_flux(mag) -> np.ndarray:
    """Frame-to-frame spectral change."""
```

#### Time-Domain Features

```python
from voice_audio.core.dsp import zcr, rms, energy

def zcr(frames: np.ndarray) -> np.ndarray:
    """Zero crossing rate per frame (0..1)."""

def rms(frames: np.ndarray) -> np.ndarray:
    """Root mean square energy per frame."""

def energy(frames: np.ndarray) -> np.ndarray:
    """Sum-of-squares energy per frame."""
```

#### MFCC and Mel Features

```python
from voice_audio.core.dsp import mel_filterbank, mfcc, delta

def mel_filterbank(sr, n_fft, n_mels, fmin=0.0, fmax=None) -> np.ndarray:
    """Triangular mel filterbank matrix (n_mels, n_bins)."""

def mfcc(power, sr, n_fft, n_mels=40, n_mfcc=13, fmin=20.0, fmax=None) -> tuple:
    """
    Compute MFCCs from power spectrum.
    
    Returns (mfcc, mel_energies_db) arrays.
    """

def delta(feat: np.ndarray, width: int = 9) -> np.ndarray:
    """Compute delta (velocity) features."""
```

#### Pitch and Voice Quality

```python
from voice_audio.core.dsp import pitch_autocorr, hnr_from_pitch, formants_lpc

def pitch_autocorr(frames, sr, fmin=50.0, fmax=400.0) -> tuple[np.ndarray, np.ndarray]:
    """
    Autocorrelation-based pitch tracker.
    
    Returns (f0_hz, voiced_prob) arrays. f0 is NaN for unvoiced frames.
    """

def hnr_from_pitch(frames, sr, f0_hz) -> np.ndarray:
    """Harmonic-to-noise ratio (dB) per frame."""

def formants_lpc(frames, sr, f_min_hz=90.0, f_max_hz=None, lpc_order=None) -> np.ndarray:
    """
    Estimate formant frequencies using LPC.
    
    Returns array [F1, F2, F3] in Hz.
    """
```

#### Other Functions

```python
from voice_audio.core.dsp import echo_score, skewness, kurtosis_excess, amplitude_entropy

def echo_score(y, sr, min_delay_ms=50.0, max_delay_ms=200.0) -> float:
    """Heuristic echo detection score (0..1)."""

def skewness(x: np.ndarray) -> float:
    """Statistical skewness of array."""

def kurtosis_excess(x: np.ndarray) -> float:
    """Excess kurtosis of array."""

def amplitude_entropy(y, n_bins=128) -> float:
    """Shannon entropy of amplitude histogram."""
```

---

## voice_audio.diarization

### voice_audio.diarization.baseline

Lightweight MFCC + k-means speaker diarization.

```python
from voice_audio.diarization.baseline import diarize_mfcc_kmeans, DiarizationResult

def diarize_mfcc_kmeans(
    mfcc: np.ndarray,
    speech_mask: np.ndarray,
    hop_sec: float,
    duration_sec: float,
    max_speakers: int = 4,
    num_speakers: int | None = None,
    min_segment_sec: float = 0.4,
    seed: int = 0,
) -> DiarizationResult:
    """
    Perform speaker diarization using MFCC clustering.
    
    Parameters
    ----------
    mfcc : np.ndarray
        MFCC features (n_frames, n_mfcc).
    speech_mask : np.ndarray
        Boolean mask indicating speech frames.
    hop_sec : float
        Time between frames in seconds.
    duration_sec : float
        Total audio duration.
    max_speakers : int
        Maximum speakers to detect.
    num_speakers : int, optional
        Force this number of speakers.
    min_segment_sec : float
        Minimum segment duration for merging.
    seed : int
        Random seed for reproducibility.
        
    Returns
    -------
    DiarizationResult
        Contains segments, speaker IDs, durations, and frame labels.
    """

@dataclass(frozen=True)
class DiarizationResult:
    num_speakers: int
    speaker_ids: list[int]
    speaker_durations_sec: list[float]
    speaker_time_ratio: list[float]
    segments: list[DiarizationSegment]
    frame_labels: np.ndarray  # Per-frame speaker label (-1 for non-speech)
```

### voice_audio.diarization.pyannote

Wrapper for pyannote.audio ML diarization.

```python
from voice_audio.diarization.pyannote import diarize_with_pyannote, PyannoteDiarizationResult

def diarize_with_pyannote(
    wav_path: str,
    *,
    model_id: str,
    auth_token: str | None,
    duration_sec: float,
) -> PyannoteDiarizationResult:
    """
    Run speaker diarization using pyannote.audio.
    
    Requires pyannote.audio to be installed. May require Hugging Face
    authentication for gated models.
    
    Parameters
    ----------
    wav_path : str
        Path to WAV file.
    model_id : str
        Hugging Face model identifier.
    auth_token : str, optional
        Hugging Face authentication token.
    duration_sec : float
        Audio duration for trajectory alignment.
        
    Returns
    -------
    PyannoteDiarizationResult
        Contains speaker segments and time ratios.
    """
```

---

## voice_audio.spec

### voice_audio.spec.feature_spec

Canonical feature definitions.

```python
from voice_audio.spec.feature_spec import non_ml_feature_defs, FeatureDef

def non_ml_feature_defs() -> list[FeatureDef]:
    """
    Return canonical list of non-ML feature definitions.
    
    Returns
    -------
    list[FeatureDef]
        List of feature definitions with name, type, description.
    """

@dataclass(frozen=True)
class FeatureDef:
    name: str           # Feature key name
    dtype: str          # Data type (float, int, str, list, etc.)
    description: str    # Human-readable description
    category: str       # Feature category
```

### voice_audio.spec.generate_docs

Generate documentation from feature specs.

```bash
# Regenerate feature documentation
python3 -m voice_audio.spec.generate_docs
```

This creates:
- `docs/generated/non_ml_wav_feature_spec.md`
- `docs/generated/non_ml_wav_feature_schema.md`

---

## voice_audio.utils

### voice_audio.utils.feature_nesting

Transform between nested and flat feature formats.

```python
from voice_audio.utils.feature_nesting import nest_feature_row_v2, flatten_feature_row_v2

def nest_feature_row_v2(flat: dict[str, Any]) -> dict[str, Any]:
    """
    Convert flat feature dict to nested structure.
    
    Parameters
    ----------
    flat : dict
        Flat dictionary with keys like "spectral_centroid_hz_mean".
        
    Returns
    -------
    dict
        Nested dictionary organized by category.
    """

def flatten_feature_row_v2(nested: dict[str, Any]) -> dict[str, Any]:
    """
    Convert nested feature dict to flat structure.
    
    Parameters
    ----------
    nested : dict
        Nested dictionary organized by category.
        
    Returns
    -------
    dict
        Flat dictionary with descriptive key names.
    """
```

---

## Type Annotations

The package includes a `py.typed` marker for PEP 561 compliance. Type hints are available for all public APIs.

```python
# Type checking with mypy
mypy voice_audio/
```

---

## See Also

- [User Guide](user-guide.md) - Practical usage examples
- [Architecture](architecture.md) - Module dependencies and data flow
- [Feature Spec](generated/non_ml_wav_feature_spec.md) - Complete feature list
