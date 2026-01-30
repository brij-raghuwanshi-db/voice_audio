## docs/generated/: generated documentation (do not hand-edit)

This folder contains **generated docs** produced from the canonical feature spec.

### Generated docs

- `non_ml_wav_feature_spec.md`: generated from `voice_audio/spec/feature_spec.py`
- `non_ml_wav_feature_schema.md`: generated from `voice_audio/spec/feature_spec.py`
  - Regenerate via: `python3 -m voice_audio.spec.generate_docs`

### Where interpretation outputs live

Per-sample interpretation outputs live alongside each sample under:

- `data/samples/<sample_id>/interpreted/`


