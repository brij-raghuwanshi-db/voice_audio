## Feature Implementation Matrix (Docs vs Code)

This file maps **documented features** (from `docs/archive/some_more_features/some_more_features_unique_catalog.md` + `docs/archive/some_more_features/some_more_features_ml_segmentation.md` + `docs/archive/some_more_features/some_more_features.md`) to their **actual implementation status** in this repo, using evidence from:

- `voice_audio/spec/feature_spec.py` (declared non-ML outputs)
- sample extracted outputs under `data/samples/**/extracted/*.json*` (what the extractor produces)
- sample interpreted outputs under `data/samples/**/interpreted/findings*.json` (what the interpreter produces)

### Status legend

- **Implemented in extractor (...)**: produced by extraction stage (WAV → features).
- **Implemented in interpreter (...)**: produced by interpretation stage (features → findings/evidence).
- **Partially implemented (mapping/derivation needed)**: similar signal exists but naming/shape differs (e.g., per-speaker arrays vs `speaker_0_*` fields).
- **Raw-only / upstream metadata**: expected from ingestion/DB layers, not computed from WAV by this repo.
- **Not implemented**: not produced by this repo and not seen in samples/spec outputs.

### Summary counts

| Status | Count |
|---|---:|
| Implemented in extractor (populated) | 50 |
| Implemented in extractor (present; null/disabled in samples) | 1 |
| Implemented in interpreter (populated) | 1 |
| Not implemented in this repo | 329 |
| Partially implemented (mapping/derivation needed) | 34 |
| Raw-only / upstream metadata (not produced here) | 54 |

### Docs → Code mapping table

| Feature (doc) | Doc ML category | Intended component | Repo category | Doc tag: impl | Doc tag: GPU | Doc tag: training | Status in repo | Code key(s) / mapping | Repo .py files (whole repo scan) | Evidence | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `_bronze_ingestion_time` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `_bronze_source_file` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `_gold_creation_time` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `_gold_last_updated` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `_silver_processing_time` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `accent_region` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `active_dispatchers` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `active_speech_duration` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `actual_emergency_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `admin_calls` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `age_group` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `alarm_detected` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `alert_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `anxiety_indicators_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `arousal_level` | Mixed/Depends | Interpreter | Not implemented | Mixed/Depends | Not specified in source | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Source describes these as composites; exact implementation not specified. |
| `articulation_rate_wpm` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `audio_bytes` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `audio_bytes_base64` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (present; null/disabled in samples) | audio_bytes_base64 | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `audio_checksum` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `audio_quality_score` | Mixed/Depends | Interpreter | Not implemented | Mixed/Depends | Not specified in source | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Source treats it as a quality metric; exact formula not specified. |
| `audio_quality_score_final` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_audio_snr_db` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_call_duration` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_call_quality_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_dispatcher_response_time_seconds` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_dispatcher_stress` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_pitch_caller_hz` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_pitch_dispatcher_hz` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_speech_rate_caller` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `average_speech_rate_dispatcher` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `background_noise_energy` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `background_noise_intensity` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `background_noise_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `background_sound_id` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | background_sound_id | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `bandwidth` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | bandwidth | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | DSP. |
| `bit_depth` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `bit_rate` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | bit_rate | producers: `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `breathiness_contribution` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `breathiness_mean_ratio` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `breathiness_ratio` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `breathing_difficulty_probability` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `breathing_difficulty_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `breathing_pattern_normal` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `bronze.raw_audio_files` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `bronze.streaming_audio_chunks` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `busiest_time_of_day` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `call_coherence_score` | ML-unspecified-GPU | Upstream/DB layer | Upstream | ML | Yes | Not specified in source | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs | Source tags coherence/mental status as YES ML + YES GPU; transcript “much better”. |
| `call_duration` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_duration_seconds` | Non-ML | Interpreter | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | duration_sec | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | duration_sec in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Source explicitly tags “Call Duration/Timing” as NO ML/NO GPU. |
| `call_elapsed` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_end_time` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_id` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_origin_acoustic_type` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_processing_success_rate` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_start_time` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_status` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_summary` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_timestamp` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_type_confidence` | ML-custom-GPU | Upstream/DB layer | Upstream | ML | Yes | Required (custom) | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs | ~10K labeled 911 calls (per source) + outcome linkage + weak labels. |
| `call_type_final` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `call_type_predicted` | ML-custom-GPU | Upstream/DB layer | Upstream | ML | Yes | Required (custom) | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs | ~10K labeled 911 calls (per source) + outcome linkage + weak labels. |
| `caller_coherence` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_coherence_average` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_consciousness_average` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_consciousness_level` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_cooperativeness` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_dominant_emotion` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_emotion_trajectory` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_emotional_state` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_phone_hash` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `caller_stress_at_end` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_stress_at_start` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_stress_average` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_stress_level_current` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_stress_maximum` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_stress_minimum` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_stress_reduction` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `caller_stress_trend` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `calls_per_dispatcher` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `calls_processed_today` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `chest_pain_probability` | ML-custom-GPU | Extractor | Not implemented | ML | Yes | Required (custom) | Not implemented in this repo |  |  | not found in samples/spec outputs | Labeled calls + outcomes (dispatch/hospital). |
| `child_abuse_probability` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `chunk_duration_ms` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `chunk_sequence` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `chunk_sequence_verified` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `chunk_start_offset_ms` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `classification_model_name` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `classification_model_version` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `classification_timestamp` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `clipping_percentage` | Non-ML | Interpreter | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | clipping_ratio | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | clipping_ratio in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Same family as call quality. |
| `coaching_suggestion` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `communication_style` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `compression_ratio` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `confidence_level` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `cooperation_level` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `creakiness_mean_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `credibility_score` | ML-unspecified-CPU | Extractor | Not implemented | ML | Not specified in source | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `current_timestamp` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `data_quality_confidence` |  | Extractor | Not implemented | Not specified in source | Not specified in source | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Defined as outputs, but derivation/training not specified. |
| `data_source` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dataset_split` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `de_escalation_effectiveness` | Mixed/Depends | Extractor | Not implemented | Mixed/Depends | Mixed/Depends | Required (custom) (for effectiveness) | Not implemented in this repo |  |  | not found in samples/spec outputs | QA ratings + historical calls + feedback loops (per source). |
| `de_escalation_success_rate` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `de_escalation_tips` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `deception_likelihood` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `depression_indicators_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `desperation_indicator` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `detected_pii_value` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `detection_model_name` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `detection_model_version` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `dispatcher_avg_empathy` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dispatcher_de_escalation_success` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dispatcher_effectiveness_score` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dispatcher_empathy_score` | Mixed/Depends | Upstream/DB layer | Upstream | Mixed/Depends | Mixed/Depends | Required (custom) (for effectiveness) | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs | QA ratings + historical calls + feedback loops (per source). |
| `dispatcher_id` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dispatcher_information_gathering_quality` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dispatcher_response_time_seconds` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dispatcher_stress_average` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dispatcher_stress_level` | Mixed/Depends | Upstream/DB layer | Upstream | Mixed/Depends | Mixed/Depends | Required (custom) (for effectiveness) | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs | QA ratings + historical calls + feedback loops (per source). |
| `dispatcher_stress_level_avg` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `dispatcher_stress_level_current` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `distress_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `dominant_concern` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `dominant_emotion` | ML-pretrained-GPU | Extractor | Not implemented | ML | Yes | None (pre-trained ok) | Not implemented in this repo |  |  | not found in samples/spec outputs | (N/A) |
| `dominant_emotion_confidence` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `dominant_speaker` | ML-pretrained-GPU | Extractor | Not implemented | ML | Yes | None (pre-trained ok) | Not implemented in this repo |  |  | not found in samples/spec outputs | Depends on diarization. |
| `dropout_frames` | Non-ML | Extractor | Not implemented | Non‑ML | No | None | Not implemented in this repo |  | consumers: `tools/generate_feature_implementation_matrix.py` | not found in samples/spec outputs | Same family as call quality. |
| `dropout_frames_count` | Non-ML | Extractor | Not implemented | Non‑ML | No | None | Not implemented in this repo |  | consumers: `tools/generate_feature_implementation_matrix.py` | not found in samples/spec outputs | Same family as call quality. |
| `duration_seconds` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `duress_indicator_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `dynamic_range` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | dynamic_range_p95_p05 | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | dynamic_range_p95_p05 in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `echo_detected` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | echo_detected | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `embedding_model` | ML-pretrained-GPU | Extractor | Not implemented | ML | Yes | None (pre-trained ok) | Not implemented in this repo |  |  | not found in samples/spec outputs | (N/A) |
| `embedding_model_version` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `embedding_vector` | ML-pretrained-GPU | Extractor | Not implemented | ML | Yes | None (pre-trained ok) | Not implemented in this repo |  |  | not found in samples/spec outputs | (N/A) |
| `emergency_severity` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `emergency_subtype` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emergency_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_anger` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_disgust` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_fear` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_happiness` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_label` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_model_name` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_model_version` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_neutral` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_sadness` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotion_surprise` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotional_distress_magnitude` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotional_stability` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `emotional_state_estimate` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `encryption_key_version` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `end_time_seconds` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `energy_contour_trajectory` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | energy_contour_trajectory | producers: `voice_audio/extraction/extract.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `energy_dynamic_range_db` | Non-ML | Extractor | Not implemented | Non‑ML | No | None | Not implemented in this repo |  |  | not found in samples/spec outputs | Stats/aggregation. |
| `energy_max_db` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | energy_max | consumers: `tools/generate_feature_implementation_matrix.py` | energy_max in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Stats/aggregation. |
| `energy_mean` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | energy_mean | consumers: `voice_audio/extraction/extract.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `energy_mean_db` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | energy_mean | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py` | energy_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Stats/aggregation. |
| `energy_min_db` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | energy_min | consumers: `tools/generate_feature_implementation_matrix.py` | energy_min in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Stats/aggregation. |
| `energy_normalized` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `energy_rms` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | rms_mean | consumers: `tools/generate_feature_implementation_matrix.py` | rms_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | DSP. |
| `energy_std` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | energy_std | consumers: `voice_audio/extraction/extract.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `energy_std_db` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | energy_std | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py` | energy_std in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Stats/aggregation. |
| `error_message` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `estimated_age_range` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `estimated_gender` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `estimated_wait_time_for_new_calls` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `event_id` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `event_subtype` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `event_type` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `f0_hz` | Mixed/Depends | Extractor | Not implemented | Mixed/Depends | Not specified in source | None | Not implemented in this repo |  |  | not found in samples/spec outputs | Non‑ML spec suggests non‑ML pitch extraction exists; elsewhere batch pipeline references CREPE; GPU requirement not explicitly tied to this feature alone. |
| `f0_vibrato_extent` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `f0_vibrato_rate` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `failed_triage_attempts` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `false_positive_rate` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `file_format` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `file_path` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | path | consumers: `tools/generate_feature_implementation_matrix.py` | path in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `file_size` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `file_size_bytes` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `flatness` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | flatness | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | DSP. |
| `flux` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | flux | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | DSP. |
| `formant_frequencies` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | formant_frequencies | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Non‑ML spec describes Praat LPC formant analysis. |
| `frames_processed` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `freq_response_flatness` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `frequency_bandwidth` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | bandwidth | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | bandwidth in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `fundamental_frequency_mean` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | fundamental_frequency_mean | producers: `voice_audio/extraction/extract.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `gender_female_prob` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `gender_male_prob` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `gold.call_emergency_classification` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `gold.call_summary_metrics` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `gold.ml_training_features` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `gold.psap_hourly_metrics` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `ground_truth_confidence` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `ground_truth_source` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `harmonic_to_noise_ratio_mean_db` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `has_accent` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `high_risk_calls_detected` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `hnr` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | hnr | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Non‑ML spec describes extracting via Praat/parselmouth. |
| `hour_start` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `improvement_area_1` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `improvement_area_2` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `improvement_recommendations` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `indoor_detected` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | indoor_detected | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `ingestion_ts` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `interruption_count` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `intervention_severity` | ML-custom-GPU | Extractor | Not implemented | ML | Yes | Required (custom) | Not implemented in this repo |  |  | not found in samples/spec outputs | High-risk vs normal calls (~5K + ~5K) + transcripts for context + outcomes + human labels. |
| `intimate_partner_violence_probability` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `intonation_question_probability` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `is_crying` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `is_emergency_indicator` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `is_hyperventilating` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `is_life_threatening` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `is_peak_hour` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `is_sensitive` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `is_shouting` | ML-unspecified-GPU | Extractor | Not implemented | ML | Yes | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified in source |
| `is_speech` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `is_voiced` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `jitter` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | jitter | producers: `voice_audio/extraction/extract.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Non‑ML spec describes extracting via Praat/parselmouth. |
| `jitter_contribution` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `jitter_mean_percent` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `key_moments` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `listening_duration` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | listening_duration | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `longest_silence_duration` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `masking_rule` | Mixed/Depends | Extractor | Not implemented | Mixed/Depends | No | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Source says transcript is required and mentions Presidio/spaCy NER as options; not framed as GPU-dependent. |
| `masking_timestamp` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `max_risk_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `median_dispatcher_response_time_seconds` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `medical_calls` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `medical_emergency_calls` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `medical_emergency_probability` | ML-custom-GPU | Extractor | Not implemented | ML | Yes | Required (custom) | Not implemented in this repo |  |  | not found in samples/spec outputs | Labeled calls + outcomes (dispatch/hospital). |
| `medical_emergency_score_latest` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `medical_emergency_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `medical_urgency_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mental_health_calls` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mental_health_crisis_probability` | ML-custom-GPU | Extractor | Not implemented | ML | Yes | Required (custom) | Not implemented in this repo |  |  | not found in samples/spec outputs | Labeled calls + transcripts + outcomes. |
| `mental_health_crisis_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mental_health_urgency_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_1` | Non-ML | Extractor | Not implemented | Non‑ML | No | None | Not implemented in this repo |  |  | not found in samples/spec outputs | Treated as classic DSP features in the non‑ML spec section. |
| `mfcc_1..mfcc_13` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_10` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_11` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_12` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_13` | Non-ML | Extractor | Not implemented | Non‑ML | No | None | Not implemented in this repo |  |  | not found in samples/spec outputs | Treated as classic DSP features in the non‑ML spec section. |
| `mfcc_2` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_3` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_4` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_5` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_6` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_7` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_8` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_9` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `mfcc_mean` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | mfcc_mean | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Treated as classic DSP features in the non‑ML spec section. |
| `mfcc_std` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | mfcc_std | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `model_accuracy_in_this_psap` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `most_common_call_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `music_detected` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | music_detected | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `negative_tone_probability` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `nhr` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | nhr | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Non‑ML spec describes extracting via Praat/parselmouth. |
| `noise_floor_db` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `noise_intensity` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `noise_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `non_emergency_calls` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `num_distinct_speakers` | ML-pretrained-GPU | Extractor | Not implemented | ML | Yes | None (pre-trained ok) | Not implemented in this repo |  |  | not found in samples/spec outputs | Depends on diarization. |
| `num_silence_segments` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `onset_count` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | onset_count | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Source labels these as approximate non‑ML. |
| `original_value_hash` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `outcome_prediction_quality` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `overall_call_quality_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `overall_classification_confidence` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `overall_model_confidence` |  | Extractor | Not implemented | Not specified in source | Not specified in source | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Defined as outputs, but derivation/training not specified. |
| `overall_risk_score_latest` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `overall_risk_trend` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `overdose_risk_probability` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `overlap_segments` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `pain_response_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `panic_indicators_present` | Mixed/Depends | Extractor | Not implemented | Mixed/Depends | Not specified in source | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Not specified whether rule-based or model. |
| `pause_duration_mean` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | pause_duration_mean | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `pause_frequency` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | pause_frequency | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `pii_detected` | Mixed/Depends | Extractor | Not implemented | Mixed/Depends | No | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Source says transcript is required and mentions Presidio/spaCy NER as options; not framed as GPU-dependent. |
| `pii_field_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `pii_masked_transcript` | Mixed/Depends | Extractor | Not implemented | Mixed/Depends | No | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Source says transcript is required and mentions Presidio/spaCy NER as options; not framed as GPU-dependent. |
| `pii_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `pitch_confidence` | Mixed/Depends | Extractor | Derived (not directly emitted) | Mixed/Depends | Not specified in source | None | Partially implemented (mapping/derivation needed) | voiced_prob_mean | consumers: `tools/generate_feature_implementation_matrix.py` | voiced_prob_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Depends on pitch method used. |
| `pitch_contour_trajectory` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | pitch_contour_trajectory | producers: `voice_audio/extraction/extract.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `pitch_contour_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `pitch_hz` | Mixed/Depends | Extractor | Not implemented | Mixed/Depends | Not specified in source | None | Not implemented in this repo |  |  | not found in samples/spec outputs | Non‑ML spec suggests non‑ML pitch extraction exists; elsewhere batch pipeline references CREPE; GPU requirement not explicitly tied to this feature alone. |
| `pitch_max_hz` | Non-ML | Interpreter | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | pitch_hz_max | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/interpretation/rules.py` | pitch_hz_max in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Stats/aggregation over pitch track. |
| `pitch_mean` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | pitch_mean | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `pitch_mean_hz` | Non-ML | Interpreter | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | pitch_hz_mean | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py` | pitch_hz_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Stats/aggregation over pitch track. |
| `pitch_min_hz` | Non-ML | Interpreter | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | pitch_hz_min | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/interpretation/rules.py` | pitch_hz_min in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Stats/aggregation over pitch track. |
| `pitch_range_hz` | Non-ML | Extractor | Not implemented | Non‑ML | No | None | Not implemented in this repo |  |  | not found in samples/spec outputs | Stats/aggregation over pitch track. |
| `pitch_slope_hz_per_sec` | Non-ML | Extractor | Not implemented | Non‑ML | No | None | Not implemented in this repo |  |  | not found in samples/spec outputs | Stats/aggregation over pitch track. |
| `pitch_std` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | pitch_std | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `pitch_std_hz` | Non-ML | Interpreter | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | pitch_hz_std | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py` | pitch_hz_std in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Stats/aggregation over pitch track. |
| `pitch_variance` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | pitch_hz_std, pitch_std | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | pitch_hz_std in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; pitch_std in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `pitch_variance_contribution` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `primary_recommendation` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `primary_risk_detected` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `priority_level` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `processing_status` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `property_calls` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `protocol_adherence_rate` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `psap_id` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `psap_location` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | psap_location | producers: `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `psap_rank_by_empathy` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `psap_rank_by_risk_detection` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `psap_region` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `psychosis_indicators_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `qa_annotation` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `received_timestamp` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `recommend_action` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `recommended_action` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `recommended_dispatch_type` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `recording_equipment` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `redaction_id` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `redaction_method` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `repeat_caller_count_past_year` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `repeat_caller_flag` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `reporting_date` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `resource_estimation.ambulance_units_needed` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `resource_estimation.fire_units_needed` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `resource_estimation.police_units_needed` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `resource_estimation.special_services` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `response_latency_avg` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `reviewed_by_qa_team` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `risk_flag_confidences` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `risk_flags` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `risk_trajectory` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `rms_loudness_sone` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `rms_mean` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | rms_mean |  | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `rms_std` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | rms_std |  | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `s3_file_path` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | path | consumers: `tools/generate_feature_implementation_matrix.py` | path in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `sample_rate` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | sample_rate | producers: `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `secondary_recommendations` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `segment_id` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `sentiment_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `sentiment_stability` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `sentiment_tone` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `shimmer` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | shimmer | producers: `voice_audio/extraction/extract.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Non‑ML spec describes extracting via Praat/parselmouth. |
| `shimmer_contribution` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `shimmer_mean_percent` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silence_flag` | Mixed/Depends | Extractor | Not implemented | Mixed/Depends | No | None | Not implemented in this repo |  |  | not found in samples/spec outputs | Source lists it as a feature; can be rule-based thresholding. |
| `silence_percentage` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | silence_duration_ratio | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | silence_duration_ratio in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Fits timing/silence aggregation described as feature engineering. |
| `silence_segment_avg_duration` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silence_segment_std_duration` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silver.acoustic_features_windowed` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silver.audio_events` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silver.deidentification_metadata` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silver.diarization_segments` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silver.emotion_scores_windowed` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silver.speaker_embeddings` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `silver.stress_indicators_windowed` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `siren_detected` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | siren_detected | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `snr_db` | Non-ML | Interpreter | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | snr_db_est | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | snr_db_est in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Source explicitly tags “Call Quality/SNR” as NO ML/NO GPU; also computed as DSP/quality metric. |
| `snr_mean_db` |  | Interpreter | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | snr_db_est | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | snr_db_est in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `snr_min_db` |  | Interpreter | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | snr_db_est | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | snr_db_est in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `docs/archive/some_more_features/some_more_features.md` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speaker_0` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speaker_0_duration_ms` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speaker_0_duration_seconds` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | diarization_speaker_durations_sec, pyannote_diarization_speaker_durations_sec | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | diarization_speaker_durations_sec in extracted:features_diar.jsonl, features_smoke.jsonl; pyannote_diarization_speaker_durations_sec in extracted:features_smoke.jsonl |  |
| `speaker_0_percentage` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | diarization_speaker_time_ratio, pyannote_diarization_speaker_time_ratio | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | diarization_speaker_time_ratio in extracted:features_diar.jsonl, features_smoke.jsonl; pyannote_diarization_speaker_time_ratio in extracted:features_smoke.jsonl |  |
| `speaker_1` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speaker_1_duration_ms` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speaker_1_duration_seconds` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | diarization_speaker_durations_sec, pyannote_diarization_speaker_durations_sec | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | diarization_speaker_durations_sec in extracted:features_diar.jsonl, features_smoke.jsonl; pyannote_diarization_speaker_durations_sec in extracted:features_smoke.jsonl |  |
| `speaker_1_percentage` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | diarization_speaker_time_ratio, pyannote_diarization_speaker_time_ratio | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | diarization_speaker_time_ratio in extracted:features_diar.jsonl, features_smoke.jsonl; pyannote_diarization_speaker_time_ratio in extracted:features_smoke.jsonl |  |
| `speaker_change` | ML-pretrained-GPU | Extractor | Not implemented | ML | Yes | None (pre-trained ok) | Not implemented in this repo |  | consumers: `tools/generate_feature_implementation_matrix.py` | not found in samples/spec outputs | (N/A) |
| `speaker_characteristics` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speaker_confidence` | ML-pretrained-GPU | Extractor | Not implemented | ML | Yes | None (pre-trained ok) | Not implemented in this repo |  | consumers: `tools/generate_feature_implementation_matrix.py` | not found in samples/spec outputs | (N/A) |
| `speaker_id` | ML-pretrained-GPU | Extractor | Not implemented | ML | Yes | None (pre-trained ok) | Not implemented in this repo |  | consumers: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py` | not found in samples/spec outputs | (N/A) |
| `speaker_label` | ML-pretrained-GPU | Extractor | Derived (not directly emitted) | ML | Yes | None (pre-trained ok) | Partially implemented (mapping/derivation needed) | diarization_segments, pyannote_diarization_segments | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | diarization_segments in extracted:features_diar.jsonl, features_smoke.jsonl; pyannote_diarization_segments in extracted:features_smoke.jsonl | (N/A) |
| `speaker_role` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speaker_turns` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speaking_duration` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | speaking_duration | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `spectral_bandwidth` |  | Extractor | Derived (not directly emitted) |  |  |  | Partially implemented (mapping/derivation needed) | spectral_bandwidth_hz_mean, bandwidth | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | spectral_bandwidth_hz_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; bandwidth in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `spectral_centroid` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | spectral_centroid_hz_mean, spectral_centroid_mean | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | spectral_centroid_hz_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; spectral_centroid_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | DSP. |
| `spectral_centroid_mean` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | spectral_centroid_mean | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `spectral_centroid_std` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | spectral_centroid_std | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `spectral_contrast` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `spectral_flatness` | Non-ML | Extractor | Not implemented | Non‑ML | No | None | Not implemented in this repo |  |  | not found in samples/spec outputs | DSP. |
| `spectral_flux` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `spectral_rolloff` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | spectral_rolloff_hz_mean, spectral_rolloff_mean | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | spectral_rolloff_hz_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; spectral_rolloff_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | DSP. |
| `spectral_rolloff_mean` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | spectral_rolloff_mean | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `speech_overlap_duration_seconds` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speech_overlap_percentage` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speech_rate` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | speech_rate | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `speech_rate_increase_contribution` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `speech_rate_wpm` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | speech_rate_wpm | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `speech_regularity_score` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | speech_regularity_score | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `speech_rhythm_regularity` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | speech_rhythm_regularity | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `speech_to_silence_ratio` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `start_time_seconds` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `stress_indicator_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `stress_level_category` | ML-custom-GPU | Extractor | Not implemented | ML | Yes | Required (custom) **or** Optional fine-tune | Not implemented in this repo |  |  | not found in samples/spec outputs | Historical calls + manual stress annotations + active learning (per source); exact choice depends on whether using generic model vs 911-specific. |
| `stress_level_score` | Mixed/Depends | Interpreter | Not implemented | Mixed/Depends | Not specified in source | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Source describes these as composites; exact implementation not specified. |
| `stress_model_name` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `stress_model_version` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `stress_reduction_percentage` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `stress_score` | ML-custom-GPU | Extractor | Not implemented | ML | Yes | Required (custom) **or** Optional fine-tune | Not implemented in this repo |  |  | not found in samples/spec outputs | Historical calls + manual stress annotations + active learning (per source); exact choice depends on whether using generic model vs 911-specific. |
| `suicide_ideation_markers` | ML-custom-GPU | Extractor | Not implemented | ML | Yes | Required (custom) | Not implemented in this repo |  |  | not found in samples/spec outputs | High-risk vs normal calls (~5K + ~5K) + transcripts for context + outcomes + human labels. |
| `suicide_risk_calls` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `suicide_risk_score` | ML-custom-GPU | Extractor | Not implemented | ML | Yes | Required (custom) | Not implemented in this repo |  |  | not found in samples/spec outputs | High-risk vs normal calls (~5K + ~5K) + transcripts for context + outcomes + human labels. |
| `suicide_risk_score_latest` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `suicide_risk_trend` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `suspected_weapon_present` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `target_emergency_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `target_has_suicide_risk` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `target_has_violence` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `target_has_weapon` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `target_priority_level` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `tempo` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | tempo | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Source labels these as approximate non‑ML. |
| `temporal_centroid` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `total_call_duration_hours` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `total_calls_in_hour` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `total_silence_duration` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | silence_duration_ratio, duration_sec | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | silence_duration_ratio in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; duration_sec in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Fits timing/silence aggregation described as feature engineering. |
| `total_silence_seconds` | Non-ML | Extractor | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | silence_duration_ratio, duration_sec | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/diarization/pyannote.py`, `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | silence_duration_ratio in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; duration_sec in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Fits timing/silence aggregation described as feature engineering. |
| `total_speakers` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `total_speaking_time_caller_seconds` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `total_speaking_time_dispatcher_seconds` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `traffic_detected` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | traffic_detected | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `training_run_id` |  | Upstream/DB layer | Upstream |  |  |  | Raw-only / upstream metadata (not produced here) | (expected from ingestion/CTI/DB layer) |  | docs: schema/table fields; not in extractor outputs |  |
| `transcript_available` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `transcript_confidence` | ML-pretrained-CPU | Extractor | Not implemented | ML | Not specified in source | None (pre-trained ok) | Not implemented in this repo |  | consumers: `tools/generate_feature_implementation_matrix.py` | not found in samples/spec outputs | Generated by ASR (Whisper/AWS). GPU need depends on deployment; source doesn’t mandate GPU for ASR in the summary table. |
| `transcript_text` | ML-pretrained-CPU | Extractor | Not implemented | ML | Not specified in source | None (pre-trained ok) | Not implemented in this repo |  | consumers: `tools/generate_feature_implementation_matrix.py` | not found in samples/spec outputs | Generated by ASR (Whisper/AWS). GPU need depends on deployment; source doesn’t mandate GPU for ASR in the summary table. |
| `transcription_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `transmission_quality` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `triage_accuracy_percentage` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `turn_count` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  | consumers: `voice_audio/interpretation/rules.py` | not found in samples/spec outputs |  |
| `turn_efficiency_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `tv_radio_detected` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | tv_radio_detected | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `type_confidence` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `unconsciousness_risk_probability` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `unmasked_authorized_user` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `unmasked_timestamp` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `urgency_index` | Mixed/Depends | Interpreter | Not implemented | Mixed/Depends | Not specified in source | Not specified in source | Not implemented in this repo |  |  | not found in samples/spec outputs | Source describes these as composites; exact implementation not specified. |
| `urgency_level` |  | Interpreter | Non-ML (DSP/rules) |  |  |  | Implemented in interpreter (populated) | urgency_level | consumers: `voice_audio/interpretation/rules.py` | interpreted samples: findings.json, findings_diar.json, findings_smoke.json |  |
| `urgency_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `utterance_confidence` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `utterance_text` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `vad_probability` | ML-pretrained-CPU | Interpreter | Derived (not directly emitted) | ML | No | None (pre-trained ok) | Partially implemented (mapping/derivation needed) | voice_activity_ratio | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/extraction/extract.py`, `voice_audio/interpretation/rules.py`, `voice_audio/spec/feature_spec.py` | voice_activity_ratio in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Source lists VAD as pre-trained (Silero/WebRTC) with low latency; GPU not required. |
| `validation_passed` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `vibrato_depth` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | vibrato_depth | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Non‑ML spec describes simple signal processing on f0 contour. |
| `vibrato_frequency` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | vibrato_frequency | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Non‑ML spec describes simple signal processing on f0 contour. |
| `violence_calls` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `violence_risk_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `violence_risk_score_latest` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `violence_type` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `violence_urgency_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `vocal_desperation_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `vocal_strain_mean_indicator` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `vocal_tract_length_mm` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `vocal_vibrato_presence` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `voice_activity_ratio` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | voice_activity_ratio | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py`<br>consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `voice_clarity_score` |  | Interpreter | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `voice_jitter_percent` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `voice_probability` | Mixed/Depends | Extractor | Derived (not directly emitted) | Mixed/Depends | Not specified in source | Not specified in source | Partially implemented (mapping/derivation needed) | voiced_prob_mean | consumers: `tools/generate_feature_implementation_matrix.py` | voiced_prob_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Source shows it in window schema; could be from VAD/classifier; details not specified. |
| `voice_quality` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `voice_quality_breathiness` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | voice_quality_breathiness | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `voice_quality_roughness` | Non-ML | Extractor | Non-ML (DSP/rules) | Non‑ML | No | None | Implemented in extractor (populated) | voice_quality_roughness | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | Non‑ML spec explicitly calls these heuristic/rule-based derived scores. |
| `voice_quality_strain` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | voice_quality_strain | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `voice_shimmer_percent` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `voice_strain` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | voice_strain | producers: `voice_audio/extraction/extract.py`, `voice_audio/spec/feature_spec.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |
| `voice_tremor_contribution` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `voice_tremor_hz` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `weapon_threat_probability` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `window_duration_ms` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `window_timestamp_ms` |  | Extractor | Not implemented |  |  |  | Not implemented in this repo |  |  | not found in samples/spec outputs |  |
| `word_count` | ML-pretrained-CPU | Extractor | Not implemented | ML | Not specified in source | None (pre-trained ok) | Not implemented in this repo |  |  | not found in samples/spec outputs | Generated by ASR (Whisper/AWS). GPU need depends on deployment; source doesn’t mandate GPU for ASR in the summary table. |
| `zero_crossing_rate` | Non-ML | Interpreter | Derived (not directly emitted) | Non‑ML | No | None | Partially implemented (mapping/derivation needed) | zero_crossing_rate_mean | consumers: `tools/generate_feature_implementation_matrix.py`<br>mapped-from: `voice_audio/interpretation/rules.py` | zero_crossing_rate_mean in extracted:features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl | DSP. |
| `zero_crossing_rate_mean` |  | Extractor | Non-ML (DSP/rules) |  |  |  | Implemented in extractor (populated) | zero_crossing_rate_mean | consumers: `voice_audio/interpretation/rules.py` | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |  |

### Implemented in code but not present in docs

These keys are **produced by the repo** (extractor or interpreter) but are **not explicitly listed** in `docs/archive/some_more_features/some_more_features_unique_catalog.md`:

| Code key | Repo category | Evidence |
|---|---|---|
| `abs_peak` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `affect.stress_emotion` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `amplitude_entropy` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `amplitude_kurtosis_excess` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `amplitude_skewness` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `background.siren` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `background.transient_events` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `basic.audio_properties` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `channels` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `clipping_ratio` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `crest_factor` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `dc_offset_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `diarization.per_speaker_acoustic_proxies` | Interpreter (rules) | interpreted samples: findings_diar.json; py: voice_audio/interpretation/rules.py |
| `diarization.summary` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `diarization.turn_taking` | Interpreter (rules) | interpreted samples: findings_diar.json; py: voice_audio/interpretation/rules.py |
| `diarization_enabled` | Non-ML (baseline diarization) | extracted samples: features_diar.jsonl, features_smoke.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `diarization_num_speakers_est` | Non-ML (baseline diarization) | extracted samples: features_diar.jsonl, features_smoke.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `diarization_segment_count` | Non-ML (baseline diarization) | interpreted samples: findings_diar.json; py: voice_audio/interpretation/rules.py |
| `diarization_segments` | Non-ML (baseline diarization) | extracted samples: features_diar.jsonl, features_smoke.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `diarization_speaker_durations_sec` | Non-ML (baseline diarization) | extracted samples: features_diar.jsonl, features_smoke.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `diarization_speaker_ids` | Non-ML (baseline diarization) | extracted samples: features_diar.jsonl, features_smoke.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `diarization_speaker_time_ratio` | Non-ML (baseline diarization) | extracted samples: features_diar.jsonl, features_smoke.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `diarization_speaker_trajectory` | Non-ML (baseline diarization) | extracted samples: features_diar.jsonl, features_smoke.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `duration_sec` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/diarization/pyannote.py, voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `dynamic_range_p95_p05` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `echo_score` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `emotion_scores_0_1` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `energy_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `energy_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `energy_volatility` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `environment.echo` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `environment.indoor` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `fire_keywords` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `formant_frequencies_hz` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `fundamental_frequency` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `fundamental_frequency_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py |
| `hnr_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `hnr_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py |
| `hnr_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `hnr_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `jitter_local` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `location_keywords` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `masking_risk_0_1` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `medical_keywords` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `mel_band_1_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_1_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_1_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_1_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_2_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_2_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_2_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_2_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_3_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_3_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_3_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_3_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_4_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_4_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_4_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_4_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_5_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_5_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_5_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_5_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_6_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_6_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_6_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_6_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_7_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_7_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_7_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_7_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_8_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_8_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_8_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_band_8_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_spectrogram_db_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_spectrogram_db_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_spectrogram_db_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mel_spectrogram_db_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `meta.capabilities_limits` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `mfcc_10_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_10_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_10_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_10_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_11_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_11_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_11_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_11_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_12_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_12_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_12_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_12_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_13_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_13_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_13_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_13_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_1_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_1_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_1_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_1_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_2_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_2_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_2_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_2_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_3_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_3_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_3_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_3_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_4_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_4_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_4_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_4_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_5_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_5_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_5_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_5_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_6_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_6_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_6_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_6_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_7_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_7_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_7_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_7_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_8_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_8_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_8_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_8_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_9_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_9_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_9_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_9_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_10_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_10_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_10_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_10_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_11_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_11_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_11_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_11_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_12_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_12_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_12_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_12_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_13_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_13_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_13_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_13_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_1_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_1_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_1_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_1_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_2_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_2_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_2_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_2_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_3_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_3_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_3_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_3_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_4_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_4_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_4_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_4_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_5_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_5_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_5_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_5_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_6_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_6_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_6_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_6_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_7_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_7_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_7_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_7_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_8_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_8_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_8_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_8_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_9_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_9_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_9_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta2_9_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_10_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_10_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_10_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_10_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_11_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_11_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_11_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_11_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_12_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_12_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_12_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_12_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_13_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_13_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_13_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_13_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_1_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_1_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_1_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_1_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_2_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_2_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_2_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_2_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_3_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_3_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_3_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_3_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_4_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_4_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_4_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_4_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_5_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_5_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_5_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_5_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_6_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_6_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_6_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_6_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_7_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_7_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_7_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_7_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_8_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_8_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_8_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_8_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_9_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_9_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_9_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `mfcc_delta_9_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `multi_speaker_likelihood_0_1` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `num_samples` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `onsets_per_sec_est` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `path` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `pause_count` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `pause_duration_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `pause_duration_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `peak_to_peak` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `per_speaker` | Non-ML (DSP/rules) | interpreted samples: findings_diar.json; py: voice_audio/interpretation/rules.py |
| `pitch.summary` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `pitch_cv` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `pitch_hz_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/interpretation/rules.py |
| `pitch_hz_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py |
| `pitch_hz_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/interpretation/rules.py |
| `pitch_hz_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py |
| `pitch_instability` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `pitch_tracker_fmax_hit_ratio_est` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `pitch_vibrato_freq` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `pyannote_diarization_enabled` | ML-pretrained-CPU/GPU (runtime) | extracted samples: features_smoke.jsonl; py: voice_audio/diarization/pyannote.py, voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py |
| `pyannote_diarization_model_id` | ML-pretrained-CPU/GPU (runtime) | extracted samples: features_smoke.jsonl; py: voice_audio/diarization/pyannote.py, voice_audio/extraction/extract.py |
| `pyannote_diarization_segments` | ML-pretrained-CPU/GPU (runtime) | extracted samples: features_smoke.jsonl; py: voice_audio/diarization/pyannote.py, voice_audio/extraction/extract.py |
| `pyannote_diarization_speaker_durations_sec` | ML-pretrained-CPU/GPU (runtime) | extracted samples: features_smoke.jsonl; py: voice_audio/diarization/pyannote.py, voice_audio/extraction/extract.py |
| `pyannote_diarization_speaker_ids` | ML-pretrained-CPU/GPU (runtime) | extracted samples: features_smoke.jsonl; py: voice_audio/diarization/pyannote.py, voice_audio/extraction/extract.py |
| `pyannote_diarization_speaker_time_ratio` | ML-pretrained-CPU/GPU (runtime) | extracted samples: features_smoke.jsonl; py: voice_audio/diarization/pyannote.py, voice_audio/extraction/extract.py |
| `pyannote_diarization_speaker_trajectory` | ML-pretrained-CPU/GPU (runtime) | extracted samples: features_smoke.jsonl; py: voice_audio/diarization/pyannote.py, voice_audio/extraction/extract.py |
| `quality.intelligibility_risk` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `quality.signal_health` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `recommended_actions` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `rms_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `rms_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `scene.multi_speaker_likelihood` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `semantics.keywords_requires_asr` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `severity_keywords` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `shimmer_local` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `silence_duration_ratio` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `snr_db_est` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `spectral.summary` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `spectral_bandwidth_hz_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_bandwidth_hz_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_bandwidth_hz_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_bandwidth_hz_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_centroid_hz_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_centroid_hz_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/interpretation/rules.py |
| `spectral_centroid_hz_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_centroid_hz_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_1_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_1_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_1_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_1_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_2_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_2_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_2_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_2_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_3_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_3_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_3_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_3_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_4_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_4_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_4_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_4_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_5_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_5_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_5_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_5_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_6_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_6_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_6_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_6_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_contrast_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py |
| `spectral_crest_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_crest_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_crest_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_crest_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_entropy_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_entropy_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/interpretation/rules.py |
| `spectral_entropy_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_entropy_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_flatness_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_flatness_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/interpretation/rules.py |
| `spectral_flatness_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_flatness_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_flux_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_flux_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/interpretation/rules.py |
| `spectral_flux_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_flux_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_rolloff_hz_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_rolloff_hz_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/interpretation/rules.py |
| `spectral_rolloff_hz_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_rolloff_hz_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_rolloff_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `spectral_slope_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_slope_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_slope_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `spectral_slope_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `speech rate` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, non_ml_features.jsonl |
| `speech_rate_wpm_est` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `speech_segment_count` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `speech_segment_duration_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `speech_segment_duration_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `speech_segment_duration_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/spec/feature_spec.py |
| `stress_label` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `stress_score_0_1` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `tempo_bpm_est` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `timing.activity` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `timing.rhythm` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `total_turns` | Non-ML (DSP/rules) | interpreted samples: findings_diar.json; py: voice_audio/interpretation/rules.py |
| `transient_event_likelihood_0_1` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `triage.urgency` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: tools/generate_feature_implementation_matrix.py, voice_audio/interpretation/rules.py |
| `urgency_score_0_100` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `vibrato_depth_hz` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `vibrato_frequency_hz` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl; py: voice_audio/extraction/extract.py, voice_audio/interpretation/rules.py, voice_audio/spec/feature_spec.py |
| `violence_keywords` | Non-ML (DSP/rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `voice_quality.summary` | Interpreter (rules) | interpreted samples: findings.json, findings_diar.json, findings_smoke.json; py: voice_audio/interpretation/rules.py |
| `voiced_prob_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `voiced_prob_mean` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `voiced_prob_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `voiced_prob_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `zero_crossing_rate_max` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `zero_crossing_rate_min` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |
| `zero_crossing_rate_std` | Non-ML (DSP/rules) | extracted samples: features.json, features.jsonl, features_diar.jsonl, features_smoke.jsonl, non_ml_features.jsonl |

### Candidate non-ML features (not implemented) that are implementable in this repo (audio-only)

Below is a **complete list** (based on the 329 rows with **Status = “Not implemented in this repo”**) of features that are **very likely implementable as non‑ML** in this repo using **classic DSP + deterministic rules** on the WAV signal (and basic WAV metadata), **without** ASR/NLP and **without** trained ML models.

**Count**: 61

- `articulation_rate_wpm`
- `audio_bytes`
- `audio_checksum`
- `average_audio_snr_db`
- `background_noise_energy`
- `background_noise_intensity`
- `background_noise_type`
- `bit_depth`
- `dropout_frames`
- `dropout_frames_count`
- `duration_seconds`
- `end_time_seconds`
- `energy_dynamic_range_db`
- `energy_normalized`
- `f0_hz`
- `f0_vibrato_extent`
- `f0_vibrato_rate`
- `frames_processed`
- `freq_response_flatness`
- `harmonic_to_noise_ratio_mean_db`
- `jitter_contribution`
- `jitter_mean_percent`
- `longest_silence_duration`
- `mfcc_1`
- `mfcc_1..mfcc_13`
- `mfcc_10`
- `mfcc_11`
- `mfcc_12`
- `mfcc_13`
- `mfcc_2`
- `mfcc_3`
- `mfcc_4`
- `mfcc_5`
- `mfcc_6`
- `mfcc_7`
- `mfcc_8`
- `mfcc_9`
- `noise_floor_db`
- `noise_intensity`
- `noise_type`
- `num_silence_segments`
- `pitch_contour_type`
- `pitch_hz`
- `pitch_range_hz`
- `pitch_slope_hz_per_sec`
- `pitch_variance_contribution`
- `rms_loudness_sone`
- `shimmer_contribution`
- `shimmer_mean_percent`
- `silence_flag`
- `silence_segment_avg_duration`
- `silence_segment_std_duration`
- `spectral_contrast`
- `spectral_flatness`
- `spectral_flux`
- `speech_rate_increase_contribution`
- `speech_to_silence_ratio`
- `start_time_seconds`
- `temporal_centroid`
- `voice_jitter_percent`
- `voice_shimmer_percent`

