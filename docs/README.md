# Documentation

Welcome to the voice_audio documentation. This directory contains all documentation for the project.

## Quick Links

| I want to... | Go to... |
|-------------|----------|
| Get started quickly | [Getting Started](getting-started.md) |
| Learn how to use the CLI | [User Guide](user-guide.md#cli-reference) |
| Use the Python library | [User Guide](user-guide.md#python-library) |
| Understand the code structure | [Architecture](architecture.md) |
| Look up a function | [API Reference](api-reference.md) |
| See all available features | [Feature Spec](generated/non_ml_wav_feature_spec.md) |
| Understand terminology | [Glossary](glossary.md) |
| Contribute to the project | [Contributing](../CONTRIBUTING.md) |

---

## Documentation Index

### Getting Started

- **[Getting Started](getting-started.md)** - Prerequisites, installation, first steps, and common issues

### User Documentation

- **[User Guide](user-guide.md)** - Complete guide to using voice_audio
  - CLI reference for `voice-audio-extract` and `voice-audio-interpret`
  - Python library usage and examples
  - Configuration options
  - Output formats
  - Advanced usage patterns

### Reference

- **[API Reference](api-reference.md)** - Detailed documentation for all modules and functions
  - `voice_audio.extraction` - Feature extraction
  - `voice_audio.interpretation` - Rule-based interpretation
  - `voice_audio.core` - DSP primitives and WAV I/O
  - `voice_audio.diarization` - Speaker diarization
  - `voice_audio.spec` - Feature specifications
  - `voice_audio.utils` - Utility functions

- **[Glossary](glossary.md)** - Standardized terminology used throughout the project

### Architecture & Design

- **[Architecture](architecture.md)** - System design, module map, and data flow diagrams
- **[System Architecture](system_architecture.md)** - Deployment context and reference architecture
- **[Repo Layout](repo_layout.md)** - Detailed directory structure and file mapping

### Feature Documentation

- **[Feature Spec](generated/non_ml_wav_feature_spec.md)** - Complete list of extracted features (auto-generated)
- **[Feature Schema](generated/non_ml_wav_feature_schema.md)** - Tabular schema of all features (auto-generated)
- **[Feature Implementation Matrix](feature_implementation_matrix.md)** - Implementation status of features

### Web Application

- **[Webapp README](../webapp/README.md)** - Setting up and running the web UI

### Contributing

- **[Contributing Guide](../CONTRIBUTING.md)** - How to contribute to the project
  - Development setup
  - Code style guidelines
  - Testing requirements
  - Pull request process

---

## Auto-Generated Documentation

The `generated/` subdirectory contains documentation that is automatically generated from code:

```bash
# Regenerate feature documentation
python3 -m voice_audio.spec.generate_docs
```

**Do not edit files in `generated/` directly** - your changes will be overwritten.

---

## Documentation Standards

### File Format
- All documentation is written in Markdown
- Use ATX-style headers (`#`, `##`, `###`)
- Include a table of contents for longer documents

### Code Examples
- All code examples should be tested and working
- Use syntax highlighting with language specifiers
- Include expected output where helpful

### Linking
- Use relative links between documentation files
- Link to source code when referencing specific implementations

---

## Archived Documentation

The `archive/` subdirectory contains older documentation kept for reference:

- `archive/sample_legacy.md` - Previous system architecture draft
- `archive/some_more_features/` - Feature research and planning documents

These files are not part of the canonical documentation but may contain useful historical context.

## Unused Documentation

The `unused/` subdirectory contains documentation files that are not currently linked or utilized:

- `nested_v2_key_index_from_sample.md`
- `transcript_impact_matrix.md`
- `features_catalog_from_some_more_features.md`
- `audio_features_analysis.md`

These may be candidates for deletion or integration into the main documentation.

---

## Need Help?

1. Check the [Getting Started](getting-started.md) guide
2. Search the documentation for your question
3. Review the [Glossary](glossary.md) for unfamiliar terms
4. Open a [GitHub Issue](https://github.com/your-org/voice_audio/issues) if you can't find an answer