# Unique Feature & Field Catalog (Derived *only* from `some_more_features.md`)

This document is an **improved, de-duplicated, easy-to-scan catalog** of every feature/field name that is **explicitly mentioned** in `some_more_features.md`.

## What this document does (and does not) do

- **Does**
  - **Lists all explicitly named features/fields** found in `some_more_features.md` (including “feature” vectors and table schema columns).
  - **Ensures uniqueness** via a canonical name, plus **aliases** when the source uses multiple names for the same concept.
  - **Adds clear descriptions** and (when stated) units / level (frame/window/call/table-field) / “requires ML?”.
  - **Flags gaps** where the source claims counts (e.g., “142 non‑ML features”, “42 features per frame”) but does **not** enumerate all names.
- **Does not**
  - Invent any new feature names or counts.
  - Reconcile placeholder text like “100+ feature columns” into a list (because the source does not specify them).

## Canonicalization rules (how uniqueness is enforced)

- **Canonical name**: the preferred single name used in this catalog.
- **Aliases**: alternate names used in the source for the same concept (e.g., `pitch_mean` vs `fundamental_frequency_mean`).
- **Level**
  - **file/header**: derived from WAV header or file bytes
  - **frame/window**: computed per fixed time slice (e.g., 100ms)
  - **call-level**: aggregated across a full call
  - **model-output**: produced by an ML model (risk scores, labels)
  - **table-field**: schema column (metadata/serving tables)
- **ML Required**
  - **No**: explicitly described as rule-based / DSP / metadata
  - **Yes**: explicitly described as requiring diarization/event/emotion/stress models, ASR, NER, etc.
  - **Mixed/Depends**: source suggests heuristics exist but also indicates ML is needed for accurate versions

---

## 1) Core Identifiers & Audio/File Metadata (table-field / file/header)

These appear across Bronze/Silver/Gold schemas and examples.

### 1.1 Call and source identifiers

- **call_id**: unique call identifier.
- **psap_id**: public safety answering point identifier.
- **psap_location**: PSAP location string (also used as a grouping field).
- **data_source**: e.g., batch vs real-time.
- **dispatcher_id**: dispatcher identifier.
- **caller_phone_hash**: hashed caller phone.

### 1.2 Time and file references

- **call_timestamp**: when the call originated.
- **call_start_time**: (appears as a time field in Gold schema).
- **call_end_time**: (appears as a time field in Gold schema).
- **ingestion_ts**: ingestion timestamp (Bronze example table).
- **received_timestamp**: timestamp received (appears in multiple schemas).
- **file_path / s3_file_path / audio_file_path**: reference to audio file in object storage.
- **file_size / file_size_bytes / audio_file_size_bytes**: file size.
- **audio_checksum**: integrity verification hash.

### 1.3 Audio format/header fields

Canonical names + aliases:

- **sample_rate** *(aliases: none)*: Hz (e.g., 8000).
- **channels** *(aliases: none)*: channel count (telephony often 1).
- **bit_depth** *(aliases: none)*: bits per sample (e.g., 16).
- **bit_rate** *(aliases: none)*: bits/second (computed from header, per the non‑ML spec section).
- **encoding**: e.g., PCM / ulaw / alaw (schema).
- **file_format**: e.g., WAV (schema).
- **audio_bytes_base64**: base64-encoded audio bytes (non‑ML spec section).
- **audio_bytes**: binary audio chunk bytes (streaming schema).

### 1.4 Audio validation/quality fields (metadata-quality)

From Bronze + “audio_quality_metrics” tables and examples:

- **snr_db** *(aliases: `snr_mean_db`, `snr_min_db` in call-level list)*: signal-to-noise ratio.
- **clipping_percentage**: percent saturated samples/frames.
- **dropout_frames / dropout_frames_count**: count of missing audio frames.
- **frequency_bandwidth**: bandwidth metric (metadata table).
- **audio_quality_score / audio_quality_score_final**: overall 0–100 (source describes range for call-level score).
- **validation_passed**: boolean.

---

## 2) Frame/Window Acoustic Features (frame/window)

The source describes per-frame extraction (100ms) and real-time streaming window features (100ms sliding windows), but **does not enumerate every single named column** for the “42 features per frame” claim. This section lists the **explicitly named** ones.

### 2.1 MFCC

- **mfcc_1 … mfcc_13**: MFCC coefficients used in per-window/per-frame records and schemas.
- **mfcc_mean** *(alias family: `mfcc_1_mean…mfcc_13_mean`)*: mean of MFCCs (non‑ML spec section).
- **mfcc_std** *(alias family: `mfcc_1_std…mfcc_13_std`)*: std dev of MFCCs (non‑ML spec section).

### 2.2 Spectral features (explicit names)

- **spectral_centroid** *(call-level aliases below)*: “center of mass of spectrum”.
  - **spectral_centroid_mean**
  - **spectral_centroid_std**
- **spectral_rolloff** *(call-level alias: `spectral_rolloff_mean`)*:
  - **spectral_rolloff_mean**
- **spectral_bandwidth** *(alias: `bandwidth`)*:
  - **bandwidth**
- **spectral_flux** *(alias: `flux`)*:
  - **flux**
- **spectral_flatness** *(aliases: `flatness`, `spectral_flatness`)*:
  - **flatness**
  - **spectral_flatness**
- **chroma (mean, std)**: the source mentions “Chroma (mean, std)” but does not provide specific field names beyond that phrase.
- **spectral_contrast**: the source mentions contrast but does not provide a concrete schema field name for it.

### 2.3 Energy / loudness / temporal features (explicit names)

- **zero_crossing_rate** *(aliases: `zero_crossing_rate_mean`)*:
  - **zero_crossing_rate_mean**
- **rms** *(aliases: `rms_mean`, `rms_std`, `energy_rms`)*:
  - **rms_mean**
  - **rms_std**
  - **energy_rms**
- **energy_mean** *(aliases: `energy_mean_db` at call-level)*:
  - **energy_mean**
- **energy_std** *(aliases: `energy_std_db` at call-level)*:
  - **energy_std**
- **silence_flag / is_speech / is_voiced**:
  - **silence_flag** (named in streaming-feature list)
  - **is_speech** (diarization segment schema)
  - **is_voiced** (acoustic_features_windowed schema)
- **temporal_centroid**: “center of mass of energy” (named in per-frame list).

### 2.4 Pitch / voice probability / voicing (explicit names)

- **pitch_hz** *(aliases: `f0_hz`, `pitch_mean`, `fundamental_frequency_mean`)*:
  - **f0_hz** (streaming feature message example)
  - **pitch_hz** (window schema)
- **pitch_confidence**: voicing confidence for pitch (window example).
- **voice_probability / voiced_probability / vad_probability**:
  - **voice_probability** (window schema + streaming list)
  - **vad_probability** (window schema)

### 2.5 Non-ML “tempo/onset” (explicit names)

- **tempo**
- **onset_count**

---

## 3) Voice Quality & Prosody (frame/window + call-level aggregates)

The source mixes raw measurements and derived heuristics. Names below are **only those explicitly stated**.

### 3.1 Micro-variation / periodicity metrics

- **jitter**
- **shimmer**
- **hnr** (harmonics-to-noise ratio)
- **nhr** (noise-to-harmonics ratio)

### 3.2 Derived “voice quality” scores (explicit names)

From the non‑ML spec section (rule-based heuristics):

- **voice_quality_roughness**
- **voice_quality_breathiness**
- **voice_quality_strain** *(alias: `voice_strain`)*
- **voice_strain**

### 3.3 Formants / vocal tract

- **formant_frequencies** (array of formant values)
- **vocal_tract_length_mm** (speaker characteristics table)

### 3.4 Vibrato

- **vibrato_frequency**
- **vibrato_depth**
- **f0_vibrato_rate** *(named only as “F0 vibrato rate”; no exact schema field name given)*
- **f0_vibrato_extent** *(named only as “F0 vibrato extent”; no exact schema field name given)*

---

## 4) Speech/Timing/Rhythm/Pause Metrics (mostly call-level; some can be windowed)

### 4.1 Non-ML approximations (explicit names)

From the non‑ML spec section:

- **voice_activity_ratio**
- **speaking_duration**
- **listening_duration**
- **speech_rate_wpm** *(alias: `speech_rate`)*
- **speech_rate**
- **pause_frequency**
- **pause_duration_mean**
- **speech_rhythm_regularity** *(alias: `speech_regularity_score`)*
- **speech_regularity_score**
- **pitch_contour_trajectory**
- **energy_contour_trajectory** *(appears in the user’s requested schema list inside the source; the doc does not add further definition beyond listing it)*

### 4.2 Call-level timing & silence features (explicit names)

From the “F1: CALL-LEVEL AGGREGATED FEATURES” section:

- **call_duration_seconds**
- **active_speech_duration**
- **total_silence_duration**
- **speech_to_silence_ratio**
- **longest_silence_duration**
- **num_silence_segments**
- **silence_segment_avg_duration**
- **silence_segment_std_duration**
- **response_latency_avg**
- **turn_count**

Also included as call-level metrics later:

- **total_silence_seconds**
- **silence_percentage**
- **frames_processed** (serving table field)
- **call_elapsed** (serving table field)

---

## 5) Speaker / Diarization / Interaction Features

### 5.1 Diarization (frame/window + call-level)

**ML Required: Yes** (the source explicitly uses pyannote diarization).

Explicit fields:

- **speaker_id** *(note: used in one diarization frame schema; elsewhere speaker labels appear as `speaker_0`, `speaker_1`, or `Speaker_1`)*  
- **speaker_change**
- **conf** *(confidence for speaker label; name appears as `conf` in S2 example)*
- **total_speakers** (per-call aggregate mentioned)
- **speaker_0_duration_ms**
- **speaker_1_duration_ms**

### 5.2 Speaker characteristics (call-level per speaker)

From `speaker_characteristics` (S3) example:

- **gender_male_prob**
- **gender_female_prob**
- **age_group**
- **vocal_tract_length_mm**
- **voice_quality**
- **emotional_state_estimate**
- **credibility_score**

### 5.3 Interaction / overlap / interruptions (explicit names)

Some appear as call-level features or schema fields:

- **speech_overlap_duration_seconds**
- **speech_overlap_percentage**
- **interruptions**
- **overlap_segments**
- **turn_efficiency_score**

Important note from the non‑ML spec section:

- **interruption_count** and **overlap_duration** are explicitly called out as **ML-dependent** (unless channels are separated).

---

## 6) Environment / Background Context

### 6.1 Non-ML background/environment flags (explicit names)

From the non‑ML spec section:

- **background_sound_id** (rule-based label suggested)
- **siren_detected**
- **music_detected**
- **traffic_detected**
- **tv_radio_detected**
- **indoor_detected**
- **echo_detected**

### 6.2 Call-level environment context (explicit names)

From the call-level aggregated features section:

- **call_origin_acoustic_type** (e.g., indoor/outdoor/vehicle)
- **background_noise_intensity**
- **alarm_detected**

The source also names, but does not strictly define as schema fields:

- **background_noise_type** (string examples like traffic/siren/clean)
- **noise_type** (detected noise category)
- **noise_intensity**
- **background_noise_energy**
- **freq_response_flatness**
- **dynamic_range**

---

## 7) Call-Level Aggregated Features (F1) — Full explicit list

This is the cleanest fully enumerated “feature list” block in the source: **74 aggregated features per call** are claimed and the names below are the explicit ones shown.

### 7.1 Duration & Timing

- call_duration_seconds
- active_speech_duration
- total_silence_duration
- speech_to_silence_ratio
- longest_silence_duration
- num_silence_segments
- silence_segment_avg_duration
- silence_segment_std_duration
- response_latency_avg
- turn_count

### 7.2 Pitch / Prosodic

- pitch_mean_hz
- pitch_std_hz
- pitch_min_hz
- pitch_max_hz
- pitch_range_hz
- pitch_slope_hz_per_sec
- pitch_contour_type
- vocal_vibrato_presence
- intonation_question_probability
- articulation_rate_wpm

### 7.3 Energy / Loudness

- energy_mean_db
- energy_std_db
- energy_min_db
- energy_max_db
- energy_dynamic_range_db
- rms_loudness_sone

### 7.4 Voice Quality

- harmonic_to_noise_ratio_mean_db
- jitter_mean_percent
- shimmer_mean_percent
- breathiness_mean_ratio
- creakiness_mean_score
- vocal_strain_mean_indicator

### 7.5 Speaker Diarization

- num_distinct_speakers
- speaker_0_duration_seconds
- speaker_1_duration_seconds
- speaker_0_percentage
- speaker_1_percentage
- dominant_speaker
- speech_overlap_duration_seconds
- speech_overlap_percentage

### 7.6 Audio Quality

- snr_mean_db
- snr_min_db
- background_noise_type
- clipping_percentage
- dropout_frames_count
- audio_quality_score

### 7.7 Emotional / Behavioral composites

- stress_level_score
- urgency_index
- panic_indicators_present
- arousal_level
- emotional_stability
- confidence_level
- cooperation_level
- sentiment_tone
- negative_tone_probability
- desperation_indicator

### 7.8 Environmental context

- call_origin_acoustic_type
- background_noise_intensity
- siren_detected
- alarm_detected

### 7.9 Special indicators

- breathing_difficulty_score
- pain_response_score
- call_coherence_score
- repeat_caller_flag
- repeat_caller_count_past_year

---

## 8) Risk/Model Output Features (F2) — Full explicit list (model-output)

These are described as ML outputs (Layer 4).

### 8.1 Suicide risk detection

- suicide_risk_score
- suicide_ideation_markers
- vocal_desperation_score
- emotional_distress_magnitude
- intervention_severity

### 8.2 Medical emergency risk

- medical_emergency_probability
- breathing_difficulty_probability
- chest_pain_probability
- unconsciousness_risk_probability
- overdose_risk_probability

### 8.3 Violence & safety risk

- violence_risk_score
- intimate_partner_violence_probability
- child_abuse_probability
- weapon_threat_probability
- duress_indicator_score

### 8.4 Mental health risk

- mental_health_crisis_probability
- depression_indicators_score
- anxiety_indicators_score
- psychosis_indicators_score

### 8.5 Call classification outputs

- call_type_predicted
- call_type_confidence

### 8.6 Quality & dispatch outputs

- dispatcher_empathy_score
- dispatcher_stress_level
- de_escalation_effectiveness
- caller_stress_at_start
- caller_stress_at_end
- stress_reduction_percentage

### 8.7 Overall confidence outputs

- overall_model_confidence
- data_quality_confidence

---

## 9) Transcription, PII Masking, and Audit (Mixed; some ML)

The source describes selective transcription plus PII masking, with explicit output fields.

### 9.1 Selective transcription output (S4)

- transcription_type
- transcript_text
- transcript_confidence
- word_count
- pii_detected
- pii_masked_transcript
- masking_timestamp

### 9.2 De-identification audit trail output (S5)

- pii_field_type
- original_value_hash
- masking_timestamp
- masking_rule
- confidence
- unmasked_authorized_user
- unmasked_timestamp
- reason

### 9.3 PII redaction metadata (schema later in doc)

- redaction_id
- pii_type
- start_time_seconds
- end_time_seconds
- detected_pii_value
- redaction_method
- confidence
- is_sensitive
- encryption_key_version

---

## 10) Events, Emotions, Stress (ML-heavy parts)

The source includes explicit schema fields for event detection, emotion scoring, and stress indicators. These are **ML outputs** in the architecture narrative.

### 10.1 Emotion scores (per 500ms window schema)

- emotion_anger
- emotion_fear
- emotion_sadness
- emotion_surprise
- emotion_disgust
- emotion_neutral
- emotion_happiness
- dominant_emotion
- dominant_emotion_confidence
- emotion_model_name
- emotion_model_version
- urgency_score *(explicitly labeled “derived”)*
- distress_score *(explicitly labeled “derived”)*

### 10.2 Stress indicators (per 500ms window schema)

- stress_score
- stress_level_category
- pitch_variance_contribution
- speech_rate_increase_contribution
- voice_tremor_contribution
- shimmer_contribution
- jitter_contribution
- breathiness_contribution
- pitch_variance
- speech_rate_wpm
- voice_tremor_hz
- voice_shimmer_percent
- voice_jitter_percent
- breathiness_ratio
- is_hyperventilating
- is_crying
- is_shouting
- breathing_pattern_normal
- stress_model_name
- stress_model_version

### 10.3 Audio events (per event schema)

- event_id
- event_type
- event_subtype
- start_time_seconds
- end_time_seconds
- duration_seconds
- speaker_label
- confidence
- is_emergency_indicator
- emergency_severity
- recommended_action
- detection_model_name
- detection_model_version

---

## 11) Operational / Dashboard / Aggregate Reporting Fields (table-field)

These appear in Gold serving tables and PSAP aggregates.

### 11.1 Real-time “current call state” (G1) fields shown

- current_timestamp
- frames_processed
- call_elapsed
- suicide_risk_score_latest
- medical_emergency_score_latest
- violence_risk_score_latest
- overall_risk_score_latest
- suicide_risk_trend
- overall_risk_trend
- risk_trajectory
- primary_recommendation
- secondary_recommendations
- urgency_level
- communication_style
- de_escalation_tips
- caller_stress_level_current
- dispatcher_stress_level_current
- caller_emotional_state
- overall_model_confidence

### 11.2 Final call summary (G2) fields shown

- call_duration
- call_status
- call_type_final
- primary_risk_detected
- max_risk_score
- call_summary
- key_moments
- dominant_concern
- resolution
- dispatcher_stress_level_avg
- dispatcher_empathy_score
- caller_stress_reduction
- audio_quality_score_final
- transcript_available
- improvement_area_1
- improvement_area_2
- coaching_suggestion

### 11.3 PSAP daily aggregate report (G3) fields shown

- reporting_date
- psap_region
- calls_processed_today
- total_call_duration_hours
- average_call_duration
- high_risk_calls_detected
- suicide_risk_calls
- medical_emergency_calls
- dispatcher_avg_empathy
- de_escalation_success_rate
- protocol_adherence_rate
- busiest_time_of_day
- most_common_call_type
- psap_rank_by_risk_detection
- psap_rank_by_empathy
- model_accuracy_in_this_psap
- false_positive_rate
- improvement_recommendations

---

## 12) Full explicit table-schema column inventory (SQL snippets in the source)

This section lists **every column explicitly present** in the SQL `CREATE TABLE` blocks embedded in `some_more_features.md`. (If a schema uses “... 100+ columns ...” placeholders, that part remains intentionally unspecified.)

### 12.1 `bronze.raw_audio_files`

- call_id
- psap_id
- call_timestamp
- call_duration_seconds
- s3_file_path
- file_size_bytes
- file_format
- sample_rate
- channels
- bit_depth
- encoding
- compression_ratio
- audio_checksum
- recording_equipment
- transmission_quality
- received_timestamp
- processing_status
- error_message
- _bronze_ingestion_time
- _bronze_source_file

### 12.2 `bronze.streaming_audio_chunks`

- call_id
- chunk_sequence
- chunk_start_offset_ms
- chunk_duration_ms
- audio_bytes
- received_timestamp
- chunk_sequence_verified
- _bronze_ingestion_time

### 12.3 `silver.diarization_segments`

- call_id
- segment_id
- speaker_label
- start_time_seconds
- end_time_seconds
- duration_seconds
- speaker_confidence
- is_speech
- utterance_text
- utterance_confidence
- _silver_processing_time

### 12.4 `silver.acoustic_features_windowed`

- call_id
- segment_id
- window_timestamp_ms
- window_duration_ms
- mfcc_1, mfcc_2, mfcc_3, mfcc_4, mfcc_5, mfcc_6, mfcc_7, mfcc_8, mfcc_9, mfcc_10, mfcc_11, mfcc_12, mfcc_13
- pitch_hz
- pitch_confidence
- pitch_variance
- energy_rms
- energy_normalized
- spectral_centroid
- spectral_rolloff
- spectral_flatness
- zero_crossing_rate
- is_voiced
- voice_probability
- vad_probability
- noise_floor_db
- snr_db
- _silver_processing_time

### 12.5 `silver.emotion_scores_windowed`

- call_id
- segment_id
- window_timestamp_ms
- window_duration_ms
- emotion_anger
- emotion_fear
- emotion_sadness
- emotion_surprise
- emotion_disgust
- emotion_neutral
- emotion_happiness
- dominant_emotion
- dominant_emotion_confidence
- emotion_model_name
- emotion_model_version
- urgency_score
- distress_score
- _silver_processing_time

### 12.6 `silver.stress_indicators_windowed`

- call_id
- segment_id
- window_timestamp_ms
- stress_score
- stress_level_category
- pitch_variance_contribution
- speech_rate_increase_contribution
- voice_tremor_contribution
- shimmer_contribution
- jitter_contribution
- breathiness_contribution
- pitch_variance
- speech_rate_wpm
- voice_tremor_hz
- voice_shimmer_percent
- voice_jitter_percent
- breathiness_ratio
- is_hyperventilating
- is_crying
- is_shouting
- breathing_pattern_normal
- stress_model_name
- stress_model_version
- _silver_processing_time

### 12.7 `silver.audio_events`

- call_id
- event_id
- event_type
- event_subtype
- start_time_seconds
- end_time_seconds
- duration_seconds
- speaker_label
- confidence
- is_emergency_indicator
- emergency_severity
- recommended_action
- detection_model_name
- detection_model_version
- _silver_processing_time

### 12.8 `silver.speaker_embeddings`

- call_id
- segment_id
- speaker_label
- embedding_vector
- embedding_model
- embedding_model_version
- speaker_role
- estimated_age_range
- estimated_gender
- voice_clarity_score
- has_accent
- accent_region
- _silver_processing_time

### 12.9 `silver.deidentification_metadata`

- call_id
- redaction_id
- pii_type
- start_time_seconds
- end_time_seconds
- detected_pii_value
- redaction_method
- confidence
- is_sensitive
- encryption_key_version
- _silver_processing_time

### 12.10 `gold.call_emergency_classification`

- call_id
- psap_id
- call_timestamp
- emergency_type
- emergency_subtype
- type_confidence
- priority_level
- is_life_threatening
- risk_flags
- risk_flag_confidences
- medical_emergency_type
- medical_urgency_score
- mental_health_crisis_type
- mental_health_urgency_score
- violence_type
- violence_urgency_score
- suspected_weapon_present
- recommended_dispatch_type
- resource_estimation.ambulance_units_needed
- resource_estimation.fire_units_needed
- resource_estimation.police_units_needed
- resource_estimation.special_services
- caller_consciousness_level
- caller_coherence
- caller_cooperativeness
- classification_model_name
- classification_model_version
- classification_timestamp
- overall_classification_confidence
- reviewed_by_qa_team
- qa_annotation
- actual_emergency_type
- _gold_creation_time
- _gold_last_updated

### 12.11 `gold.call_summary_metrics`

- call_id
- psap_id
- call_timestamp
- call_duration_seconds
- call_start_time
- call_end_time
- caller_stress_average
- caller_stress_maximum
- caller_stress_minimum
- caller_stress_trend
- caller_dominant_emotion
- caller_emotion_trajectory
- caller_coherence_average
- caller_consciousness_average
- dispatcher_id
- dispatcher_response_time_seconds
- dispatcher_stress_average
- dispatcher_effectiveness_score
- dispatcher_de_escalation_success
- dispatcher_information_gathering_quality
- total_speaking_time_caller_seconds
- total_speaking_time_dispatcher_seconds
- total_silence_seconds
- silence_percentage
- speaker_turns
- interruptions
- overlap_segments
- turn_efficiency_score
- average_speech_rate_caller
- average_speech_rate_dispatcher
- average_pitch_caller_hz
- average_pitch_dispatcher_hz
- sentiment_score
- sentiment_stability
- overall_call_quality_score
- outcome_prediction_quality
- _gold_creation_time

### 12.12 `gold.ml_training_features`

Explicit columns named:

- call_id
- target_emergency_type
- target_priority_level
- target_has_suicide_risk
- target_has_weapon
- target_has_violence
- ground_truth_source
- ground_truth_confidence
- dataset_split
- training_run_id
- _gold_creation_time

Not explicitly enumerated in the source:

- Feature vector columns (the source uses a placeholder: “... 100+ feature columns ...”)

### 12.13 `gold.psap_hourly_metrics`

- psap_id
- hour_start
- total_calls_in_hour
- medical_calls
- mental_health_calls
- violence_calls
- property_calls
- admin_calls
- non_emergency_calls
- average_dispatcher_response_time_seconds
- median_dispatcher_response_time_seconds
- average_call_quality_score
- triage_accuracy_percentage
- active_dispatchers
- calls_per_dispatcher
- average_dispatcher_stress
- average_audio_snr_db
- call_processing_success_rate
- failed_triage_attempts
- is_peak_hour
- estimated_wait_time_for_new_calls
- _gold_creation_time

---

## 12) “Non-ML now” vs “ML later” — explicit flags from the source

### 12.1 Explicitly described as feasible without ML (rule-based / DSP / metadata)

Examples (not exhaustive; only what the source explicitly places in the non‑ML spec and call-level aggregates):

- WAV header/metadata: `sample_rate`, `bit_rate`, `channels`, `bit_depth`, `audio_bytes_base64`, `psap_location`
- DSP stats: MFCC means/stds, spectral centroid/rolloff/bandwidth/flux/flatness, ZCR, RMS, silence ratio
- Heuristic timing: `voice_activity_ratio`, `pause_frequency`, `pause_duration_mean`, rhythm regularity scores
- Rule-based background flags (as proposed): `background_sound_id`, `siren_detected`, etc. *(note: the source also presents ML versions elsewhere)*

### 12.2 Explicitly described as requiring ML (or “cannot infer from mono without ML”)

- Speaker diarization / speaker identity fields (from mono audio): `speaker_id`, segment boundaries/roles, embeddings
- Emotion labels/scores, stress scores, event detection (screaming/gunshot/etc.) in the ML architecture
- “Semantic/interpretive” fields called out in the non‑ML spec section as ML-only:
  - `stress_indicator_score`, `deception_likelihood`, `emotion_label`, and various `alert_type` / `recommend_action` examples

---

## 13) Gaps / inconsistencies found in the source (so you don’t get surprised later)

- The document claims **“42 features per frame”** in one place, but only a subset are explicitly named there. Some groups list a count (e.g., “Voice quality (6)”) while naming fewer items.
- The document claims **“142 non‑ML features”**, but the text that follows enumerates a **much smaller explicit schema**. The remaining items are not named, so they cannot be safely listed without guessing.
- Multiple sections reuse the same concept under different names (e.g., pitch/F0), hence the aliasing in this catalog.

---

## 14) Quick unique index (canonical → aliases)

This is the “uniqueness proof” view: one concept per line, with all known aliases from the source.

- **sample_rate** → (none)
- **bit_rate** → (none)
- **channels** → (none)
- **bit_depth** → (none)
- **snr_db** → snr_mean_db, snr_min_db
- **pitch_hz** → f0_hz, pitch_mean, fundamental_frequency_mean
- **pitch_std** → fundamental_frequency_std, pitch_instability *(explicitly described as alias in the non‑ML spec section)*
- **spectral_bandwidth** → bandwidth
- **spectral_flux** → flux
- **spectral_flatness** → flatness, spectral_flatness
- **speech_rate_wpm** → speech_rate
- **voice_quality_strain** → voice_strain

*(If you want this index expanded to include every listed field above, I can do that too; I kept it short to remain readable.)*


