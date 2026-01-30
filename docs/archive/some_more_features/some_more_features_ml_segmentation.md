# Feature Segmentation: Non‑ML vs ML vs GPU‑Required ML (Derived only from `some_more_features_unique_catalog.md` + `some_more_features.md`)

This document **tags the features** listed in `some_more_features_unique_catalog.md` into:

- **Implemented without ML (DSP / rules / metadata)**
- **Implemented with ML**
- **Implemented with ML and (per source) requires GPUs**
- **Requires ML model training vs uses pre-trained models**
- **Training data sources required** (as described in the source)

## Ground rules (no guessing)

- If `some_more_features.md` **explicitly** states ML / GPU needs for a capability, that is used.
- If the source provides a **non‑ML approximation** for a capability but also describes an ML pipeline elsewhere, it is tagged **Mixed/Depends**.
- If the source does **not** specify ML/GPU/training needs for a particular feature name, it is tagged **Not specified in source** (to avoid hallucination).

---

## 1) High-level segmentation (from the source’s “Detection capabilities summary”)

The source explicitly classifies these capability families:

### 1.1 “NO ML” / Rule-based (explicit)

- **Dispatcher response time**: ML = NO, GPU = NO
- **Call quality / SNR**: ML = NO, GPU = NO
- **Call duration / timing**: ML = NO, GPU = NO

### 1.2 “PARTIAL ML” (explicit)

- **Consciousness level**: ML = PARTIAL, GPU = NO
- **Dispatcher effectiveness**: ML = PARTIAL, GPU = NO (transcript needed = YES/critical)
- **PII detection (redaction)**: ML = PARTIAL, GPU = NO (transcript needed = YES/required)

### 1.3 “YES ML + YES GPU” (explicit)

- Medical emergency classification
- Mental health crisis
- Violence/crime detection
- Stress/panic level
- Emotional state
- Speaker diarization
- Speaker demographics
- Scream/shout detection
- Gunshot detection
- Crying/whimpering
- Coughing/choking
- Breathing pattern analysis
- Wheezing detection
- Pain indicators
- Coherence/mental status
- Intoxication detection
- Background noise type
- Multi-speaker identification

Also explicitly noted:

- **GPU requirement breakdown**: “Absolutely needed: diarization, emotion, event detection, feature extraction.”

---

## 2) Model usage: Pre-trained vs custom training (from the source)

### 2.1 Pre-trained models (training not required to start)

The source lists these as ready-to-use:

- **Emotion recognition** (wav2vec 2.0 + emotion fine-tune): training **No**, fine-tuning optional
- **Speaker diarization** (pyannote.audio): training **No**, fine-tuning optional
- **Voice activity detection (VAD)** (Silero VAD or WebRTC VAD): training **No**, fine-tuning optional
- **Speech-to-text (transcription)** (Whisper / AWS Transcribe): training **No**

### 2.2 Custom models required for 911 (training required)

The source explicitly states these require training and provides rough data needs:

- **Emergency type classification**
  - **Data needed**: ~10K labeled 911 calls minimum
  - **Features used**: Audio + diarization + stress + events
- **Risk flagging** (suicide, violence, medical urgency)
  - **Data needed**: ~5K high-risk + ~5K normal calls
  - **Features used**: Emotional state + stress + events + context (transcript)
- **Dispatcher effectiveness prediction**
  - **Data needed**: ~10K calls with QA team ratings
  - **Features used**: Response time + stress reduction + caller improvement
- **Outcome prediction** (survival, hospitalization)
  - **Data needed**: ~10K calls linked to hospital/outcome data
  - **Features used**: Medical indicators from audio + demographics
- **Stress detector (911-specific)**
  - **Data needed**: ~5K calls with manual stress annotations
  - **Features used**: Pitch, rate, energy, tremor, prosody

---

## 3) Training data sources (explicitly described in the source)

The source lists the following ways to obtain labels / ground truth:

### 3.1 Primary data

- **Historical 911 calls** (customer has 100M historical calls)

### 3.2 Ground truth / outcomes

- **Hospital admission / diagnosis / outcome records** (HIPAA-compliant linkage mentioned)
- **EMS dispatch outcomes** (who was sent, arrival, admitted, etc.)
- **Police records** (incident types, arrests)
- **Follow-up wellness checks** / 48-hour outcomes

### 3.3 Human labeling / QA

- **Expert human raters / SMEs** (listen + rate call_type, suicide risk, stress level; Kappa threshold mentioned)
- **QA team ratings** (used explicitly for dispatcher effectiveness training)

### 3.4 Weak supervision / scalable labeling

- **PSAP post-call feedback** (dispatcher feedback as weak labels)
- **Dispatcher notes as labels**
- **Call duration as proxy** (weak label idea)
- **Keywords from transcript as indicators** (weak label idea; implies transcription availability)

### 3.5 Active learning loop

- Use low-confidence / conflicting predictions to prioritize human labeling, then retrain.

---

## 4) Feature-by-feature tags (for the feature names in `some_more_features_unique_catalog.md`)

This section tags the **feature-like fields** (DSP metrics, aggregates, and model outputs). Pure identifiers and storage fields (e.g., `call_id`, `file_path`) are intentionally excluded.

Legend:

- **Implementation**: Non‑ML | ML | Mixed/Depends | Not specified in source
- **GPU**: No | Yes | Maybe | Not specified in source
- **Training**: None (pre-trained ok) | Required (custom) | Optional fine-tune | Not specified in source
- **Training sources**: which data sources the source document indicates are needed (only when Training = Required)

### 4.1 Core audio quality / timing (explicit “NO ML” families)

| Feature | Implementation | GPU | Training | Notes |
|---|---:|---:|---:|---|
| snr_db | Non‑ML | No | None | Source explicitly tags “Call Quality/SNR” as NO ML/NO GPU; also computed as DSP/quality metric. |
| clipping_percentage | Non‑ML | No | None | Same family as call quality. |
| dropout_frames / dropout_frames_count | Non‑ML | No | None | Same family as call quality. |
| audio_quality_score | Mixed/Depends | Not specified in source | Not specified in source | Source treats it as a quality metric; exact formula not specified. |
| call_duration_seconds | Non‑ML | No | None | Source explicitly tags “Call Duration/Timing” as NO ML/NO GPU. |
| total_silence_duration / total_silence_seconds / silence_percentage | Non‑ML | No | None | Fits timing/silence aggregation described as feature engineering. |

### 4.2 DSP/acoustic features (explicitly described as computable without ML in the “non‑ML spec” section)

| Feature | Implementation | GPU | Training | Notes |
|---|---:|---:|---:|---|
| mfcc_* (mfcc_1..mfcc_13, mfcc_mean/std variants) | Non‑ML | No | None | Treated as classic DSP features in the non‑ML spec section. |
| spectral_centroid(_mean/_std) | Non‑ML | No | None | DSP. |
| spectral_rolloff(_mean) | Non‑ML | No | None | DSP. |
| bandwidth | Non‑ML | No | None | DSP. |
| flux | Non‑ML | No | None | DSP. |
| flatness / spectral_flatness | Non‑ML | No | None | DSP. |
| zero_crossing_rate(_mean) | Non‑ML | No | None | DSP. |
| rms_* / energy_rms | Non‑ML | No | None | DSP. |
| silence_flag | Mixed/Depends | No | None | Source lists it as a feature; can be rule-based thresholding. |
| tempo / onset_count | Non‑ML | No | None | Source labels these as approximate non‑ML. |

### 4.3 Pitch / voicing / VAD

| Feature | Implementation | GPU | Training | Notes |
|---|---:|---:|---:|---|
| pitch_hz / f0_hz | Mixed/Depends | Not specified in source | None | Non‑ML spec suggests non‑ML pitch extraction exists; elsewhere batch pipeline references CREPE; GPU requirement not explicitly tied to this feature alone. |
| pitch_confidence | Mixed/Depends | Not specified in source | None | Depends on pitch method used. |
| vad_probability | ML | No | None (pre-trained ok) | Source lists VAD as pre-trained (Silero/WebRTC) with low latency; GPU not required. |
| voice_probability | Mixed/Depends | Not specified in source | Not specified in source | Source shows it in window schema; could be from VAD/classifier; details not specified. |

### 4.4 Voice quality micro-metrics + heuristic “voice quality scores”

| Feature | Implementation | GPU | Training | Notes |
|---|---:|---:|---:|---|
| jitter / shimmer / hnr / nhr | Non‑ML | No | None | Non‑ML spec describes extracting via Praat/parselmouth. |
| voice_quality_roughness / breathiness / strain | Non‑ML | No | None | Non‑ML spec explicitly calls these heuristic/rule-based derived scores. |
| formant_frequencies | Non‑ML | No | None | Non‑ML spec describes Praat LPC formant analysis. |
| vibrato_frequency / vibrato_depth | Non‑ML | No | None | Non‑ML spec describes simple signal processing on f0 contour. |

### 4.5 Speaker diarization + speaker characteristics

These are explicitly ML-heavy in the source (diarization + demographics).

| Feature | Implementation | GPU | Training | Training sources |
|---|---:|---:|---:|---|
| speaker_id / speaker_label / speaker_change | ML | Yes | None (pre-trained ok) | (N/A) |
| speaker_confidence / conf | ML | Yes | None (pre-trained ok) | (N/A) |
| speaker_* duration/percentage/overlap fields | ML | Yes | None (pre-trained ok) | (N/A) |
| gender_*_prob / estimated_gender | ML | Yes | Not specified in source | Not specified in source |
| age_group / estimated_age_range | ML | Yes | Not specified in source | Not specified in source |
| embedding_vector / embedding_model | ML | Yes | None (pre-trained ok) | (N/A) |
| credibility_score | ML | Not specified in source | Not specified in source | Not specified in source |

### 4.6 Emotion + stress + events (windowed outputs)

The source explicitly tags these as ML + GPU.

| Feature | Implementation | GPU | Training | Training sources |
|---|---:|---:|---:|---|
| emotion_* scores, dominant_emotion | ML | Yes | None (pre-trained ok) | (N/A) |
| stress_score / stress_level_category | ML | Yes | Required (custom) **or** Optional fine-tune | Historical calls + manual stress annotations + active learning (per source); exact choice depends on whether using generic model vs 911-specific. |
| is_crying / is_shouting / is_hyperventilating | ML | Yes | Not specified in source | Not specified in source |
| event_type / event_subtype / is_emergency_indicator / emergency_severity | ML | Yes | Not specified in source | Not specified in source |

### 4.7 Call-level aggregated “F1” features

Most F1 features are described as aggregations over per-frame signals (non‑ML math), but many are composites intended to feed ML models; the source does not always say which are rule-based vs model-derived. Therefore:

- **Aggregation-style features** are tagged **Non‑ML**.
- **Semantic composites** (stress/urgency/emotional/cooperation) are tagged **Mixed/Depends** unless explicitly stated as model outputs.

Examples:

| Feature | Implementation | GPU | Training | Notes |
|---|---:|---:|---:|---|
| pitch_mean_hz / pitch_std_hz / pitch_min_hz / pitch_max_hz / pitch_range_hz / pitch_slope_hz_per_sec | Non‑ML | No | None | Stats/aggregation over pitch track. |
| energy_mean_db / energy_std_db / energy_min_db / energy_max_db / energy_dynamic_range_db | Non‑ML | No | None | Stats/aggregation. |
| num_distinct_speakers / dominant_speaker / overlap features | ML | Yes | None (pre-trained ok) | Depends on diarization. |
| stress_level_score / urgency_index / arousal_level | Mixed/Depends | Not specified in source | Not specified in source | Source describes these as composites; exact implementation not specified. |
| panic_indicators_present | Mixed/Depends | Not specified in source | Not specified in source | Not specified whether rule-based or model. |
| call_coherence_score | ML | Yes | Not specified in source | Source tags coherence/mental status as YES ML + YES GPU; transcript “much better”. |

### 4.8 Model outputs “F2” (risk scores / classifications)

These are ML outputs by definition; the source explicitly tags several of these families as GPU=YES.

| Feature | Implementation | GPU | Training | Training sources |
|---|---:|---:|---:|---|
| call_type_predicted / call_type_confidence | ML | Yes | Required (custom) | ~10K labeled 911 calls (per source) + outcome linkage + weak labels. |
| suicide_risk_score (+ suicide_ideation_markers, intervention_severity) | ML | Yes | Required (custom) | High-risk vs normal calls (~5K + ~5K) + transcripts for context + outcomes + human labels. |
| medical_emergency_probability (+ chest_pain_probability, etc.) | ML | Yes | Required (custom) | Labeled calls + outcomes (dispatch/hospital). |
| violence_* probabilities | ML | Yes | Required (custom) | Labeled calls + outcomes + human labels; transcript helps (per source). |
| mental_health_crisis_probability (+ depression/anxiety/psychosis) | ML | Yes | Required (custom) | Labeled calls + transcripts + outcomes. |
| dispatcher_empathy_score / dispatcher_stress_level / de_escalation_effectiveness | Mixed/Depends | Mixed/Depends | Required (custom) (for effectiveness) | QA ratings + historical calls + feedback loops (per source). |
| overall_model_confidence / data_quality_confidence | Not specified in source | Not specified in source | Not specified in source | Defined as outputs, but derivation/training not specified. |

### 4.9 Transcription + PII masking fields

| Feature | Implementation | GPU | Training | Notes |
|---|---:|---:|---:|---|
| transcript_text / transcript_confidence / word_count | ML | Not specified in source | None (pre-trained ok) | Generated by ASR (Whisper/AWS). GPU need depends on deployment; source doesn’t mandate GPU for ASR in the summary table. |
| pii_detected / pii_masked_transcript / masking_rule | Mixed/Depends | No | Not specified in source | Source says transcript is required and mentions Presidio/spaCy NER as options; not framed as GPU-dependent. |

---

## 5) “Requires GPU” list (explicit from the source; mapped to our catalog features)

These feature families in our catalog are **GPU-required per source**:

- **Speaker diarization & derived fields**: `speaker_*`, overlap/turn-taking features that depend on diarization, embeddings, demographics.
- **Emotion scoring features**: `emotion_*`, `dominant_emotion*`.
- **Stress model features**: `stress_score*`, stress windowed outputs, and stress-based composites when model-driven.
- **Event detection features**: `event_type`, `event_subtype`, `emergency_severity`, etc.
- **Risk/triage outputs**: `*_probability`, `*_risk_score`, and related classification outputs (call type, mental health, violence, medical) per the detection summary’s GPU=YES rows.

If you want, I can add an “**explicit-only GPU**” marker that only tags items that appear in a GPU=YES row *and* are directly named in our catalog (keeping the strictest interpretation).


