# Contributing to voice_audio

Thank you for your interest in contributing to voice_audio! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Code Style](#code-style)
- [Testing](#testing)
- [Documentation](#documentation)
- [Submitting Changes](#submitting-changes)
- [Release Process](#release-process)

---

## Code of Conduct

Please be respectful and constructive in all interactions. We aim to maintain a welcoming environment for all contributors.

---

## Getting Started

### Types of Contributions

We welcome:

- **Bug fixes** - Fix issues in existing functionality
- **New features** - Add new audio features or interpretation rules
- **Documentation** - Improve or add documentation
- **Tests** - Add test coverage
- **Performance** - Optimize existing code
- **Refactoring** - Improve code quality without changing behavior

### Finding Issues to Work On

1. Check [GitHub Issues](https://github.com/your-org/voice_audio/issues) for open issues
2. Look for issues labeled `good first issue` for beginner-friendly tasks
3. Look for issues labeled `help wanted` for tasks needing assistance

### Before You Start

1. **Check existing issues** - Your idea may already be discussed
2. **Open an issue first** - For significant changes, discuss before implementing
3. **Ask questions** - If unclear about anything, ask in the issue

---

## Development Setup

### Prerequisites

- Python 3.10+
- Git
- (Optional) Node.js 18+ for webapp development

### Setup Steps

```bash
# 1. Fork the repository on GitHub

# 2. Clone your fork
git clone https://github.com/YOUR_USERNAME/voice_audio.git
cd voice_audio

# 3. Add upstream remote
git remote add upstream https://github.com/your-org/voice_audio.git

# 4. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 5. Install in development mode with all dependencies
pip install -e ".[all]"

# 6. Verify setup
pytest --version
ruff --version
mypy --version
```

### Project Structure

```
voice_audio/
├── voice_audio/           # Main package (edit here)
│   ├── cli/               # Command-line interfaces
│   ├── core/              # DSP primitives, WAV I/O
│   ├── diarization/       # Speaker diarization
│   ├── extraction/        # Feature extraction
│   ├── interpretation/    # Rule-based interpretation
│   ├── spec/              # Feature specifications
│   └── utils/             # Shared utilities
├── tests/                 # Test files (to be created)
├── docs/                  # Documentation
├── webapp/                # Web application
└── audio_features/        # Legacy shims (avoid editing)
```

---

## Making Changes

### Workflow

1. **Sync with upstream**
   ```bash
   git fetch upstream
   git checkout main
   git merge upstream/main
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/issue-description
   ```

3. **Make your changes**
   - Write code
   - Add tests
   - Update documentation

4. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add new spectral feature"
   ```

5. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types:**
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation only
- `style:` - Code style (formatting, no logic change)
- `refactor:` - Code change that neither fixes a bug nor adds a feature
- `perf:` - Performance improvement
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

**Examples:**
```
feat(extraction): add spectral skewness feature
fix(diarization): handle empty audio files gracefully
docs(readme): add installation troubleshooting section
test(dsp): add unit tests for pitch_autocorr
```

---

## Code Style

### Python Style Guide

We use [ruff](https://github.com/astral-sh/ruff) for linting and formatting.

```bash
# Check for issues
ruff check .

# Auto-fix issues
ruff check --fix .

# Format code
ruff format .
```

### Key Style Points

1. **Type hints** - Use type annotations for all public functions
   ```python
   def extract_features(path: str, cfg: ExtractConfig | None = None) -> dict[str, Any]:
       ...
   ```

2. **Docstrings** - Use NumPy-style docstrings
   ```python
   def my_function(param1: int, param2: str) -> float:
       """
       Short description of function.
       
       Parameters
       ----------
       param1 : int
           Description of param1.
       param2 : str
           Description of param2.
           
       Returns
       -------
       float
           Description of return value.
           
       Examples
       --------
       >>> my_function(1, "test")
       0.5
       """
   ```

3. **Imports** - Group and order imports
   ```python
   # Standard library
   from __future__ import annotations
   import json
   from pathlib import Path
   
   # Third-party
   import numpy as np
   
   # Local
   from ..core import dsp
   from ..utils.feature_nesting import nest_feature_row_v2
   ```

4. **Line length** - Max 120 characters

### Type Checking

```bash
# Run mypy
mypy voice_audio/

# Check specific module
mypy voice_audio/extraction/
```

---

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=voice_audio --cov-report=html

# Run specific test file
pytest tests/test_dsp.py

# Run specific test
pytest tests/test_dsp.py::test_pitch_autocorr

# Verbose output
pytest -v
```

### Writing Tests

Create test files in the `tests/` directory:

```python
# tests/test_dsp.py
import numpy as np
import pytest
from voice_audio.core.dsp import zcr, rms, pitch_autocorr


class TestZeroCrossingRate:
    def test_zcr_silent_signal(self):
        """ZCR of zero signal should be 0."""
        frames = np.zeros((10, 256), dtype=np.float32)
        result = zcr(frames)
        assert result.shape == (10,)
        assert np.allclose(result, 0.0)
    
    def test_zcr_alternating_signal(self):
        """ZCR of alternating signal should be close to 1."""
        # Create alternating +1, -1 signal
        frame = np.array([1, -1] * 128, dtype=np.float32)
        frames = frame.reshape(1, -1)
        result = zcr(frames)
        assert result[0] > 0.9


class TestPitchAutocorr:
    def test_pitch_empty_input(self):
        """Empty input should return empty arrays."""
        frames = np.zeros((0, 256), dtype=np.float32)
        f0, voiced = pitch_autocorr(frames, sr=8000)
        assert f0.shape == (0,)
        assert voiced.shape == (0,)
    
    @pytest.mark.parametrize("freq", [100, 150, 200, 300])
    def test_pitch_sine_wave(self, freq):
        """Pitch detector should find frequency of pure sine wave."""
        sr = 8000
        t = np.arange(0, 0.5, 1/sr)
        y = np.sin(2 * np.pi * freq * t).astype(np.float32)
        
        # Frame the signal
        from voice_audio.core.dsp import frame_signal
        frames = frame_signal(y, frame_length=400, hop_length=160)
        
        f0, _ = pitch_autocorr(frames, sr=sr)
        detected = f0[np.isfinite(f0)]
        
        if detected.size > 0:
            assert np.abs(np.median(detected) - freq) < 10  # Within 10 Hz
```

### Test Guidelines

1. **Test file naming**: `test_<module>.py`
2. **Test function naming**: `test_<what_you_test>`
3. **Use fixtures** for common setup
4. **Parametrize** for testing multiple inputs
5. **Test edge cases**: empty input, NaN, inf, etc.

---

## Documentation

### Where to Document

| Change Type | Documentation Location |
|-------------|------------------------|
| New feature | `docs/user-guide.md`, function docstring |
| API change | `docs/api-reference.md`, function docstring |
| New configuration | `docs/user-guide.md` Configuration section |
| Bug fix | Commit message, possibly CHANGELOG |

### Building Documentation

Documentation is written in Markdown. After changes:

1. Review your changes render correctly
2. Update the table of contents if needed
3. Add links to related docs

### Regenerating Feature Docs

If you add new features to `voice_audio/spec/feature_spec.py`:

```bash
python3 -m voice_audio.spec.generate_docs
```

This updates:
- `docs/generated/non_ml_wav_feature_spec.md`
- `docs/generated/non_ml_wav_feature_schema.md`

---

## Submitting Changes

### Pull Request Process

1. **Ensure all checks pass**
   ```bash
   ruff check .
   mypy voice_audio/
   pytest
   ```

2. **Update documentation** if needed

3. **Create pull request** with:
   - Clear title following commit message conventions
   - Description of what changed and why
   - Reference to related issues (e.g., "Fixes #123")
   - Screenshots/examples if UI changes

4. **Respond to feedback** - Make requested changes promptly

### PR Template

```markdown
## Description
Brief description of what this PR does.

## Related Issues
Fixes #123

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation
- [ ] Refactoring
- [ ] Performance improvement

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] All tests pass
```

### Review Process

1. Maintainer reviews code
2. CI checks must pass
3. At least one approval required
4. Squash and merge preferred

---

## Release Process

Releases are managed by maintainers. The process:

1. Update version in `pyproject.toml`
2. Update CHANGELOG.md
3. Create git tag
4. GitHub Actions publishes to PyPI (if configured)

---

## Adding New Features

### Adding a New DSP Feature

1. **Add implementation** to `voice_audio/core/dsp.py`
   ```python
   def my_new_feature(frames: np.ndarray) -> np.ndarray:
       """
       Compute my new feature per frame.
       
       Parameters
       ----------
       frames : np.ndarray
           Framed signal (n_frames, frame_length).
           
       Returns
       -------
       np.ndarray
           Feature values per frame (n_frames,).
       """
       # Implementation
       return result
   ```

2. **Integrate** in `voice_audio/extraction/extract.py`
   ```python
   # In extract_non_ml_features():
   my_feat = dsp.my_new_feature(frames)
   out.update(_flatten_stats("my_feature", my_feat))
   ```

3. **Add to spec** in `voice_audio/spec/feature_spec.py`
   ```python
   FeatureDef(
       name="my_feature_mean",
       dtype="float",
       description="Mean of my new feature",
       category="time_domain",
   ),
   ```

4. **Add tests**
5. **Regenerate docs**: `python3 -m voice_audio.spec.generate_docs`

### Adding a New Interpretation Rule

1. **Edit** `voice_audio/interpretation/rules.py`
2. **Add rule** in `interpret_features()`:
   ```python
   # Check for my condition
   my_value = flat.get("my_feature_mean")
   if my_value is not None and my_value > threshold:
       findings.append(Finding(
           key="my_detection",
           severity="MEDIUM",
           title="My Detection Title",
           evidence=f"my_feature_mean={my_value:.2f}",
           interpretation="Explanation of what this means.",
       ))
   ```

---

## Questions?

- Open a [GitHub Issue](https://github.com/your-org/voice_audio/issues)
- Check existing documentation in `docs/`
- Review the [Glossary](docs/glossary.md) for terminology

Thank you for contributing!
