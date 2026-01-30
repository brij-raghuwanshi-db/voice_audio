# Legacy draft (archived)

This is a large, historical draft. Canonical docs:
- `docs/architecture.md` (repo architecture + terms)
- `docs/system_architecture.md` (concise deployment context)

---

# DATABRICKS VOICE ANALYTICS ARCHITECTURE DIAGRAM
## 911 Emergency Services - Complete System Design

---

## SYSTEM ARCHITECTURE OVERVIEW

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                          │
│              TECH COMPANY - DATABRICKS-CENTRIC ARCHITECTURE                            │
│                       911 Emergency Call Voice Analytics                                │
│                                                                                          │
│  Data Sources → Ingestion → Processing → Feature Engineering → ML/Serving → Output     │
│                                                                                          │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## LAYER 0: DATA INGESTION & ENTRY POINTS

### Batch Data Sources

```
┌─────────────────────────┐
│   AWS S3 Landing Zone   │
│  (Historical Audio)     │
│                         │
│ /voice_analytics/       │
│   /year/month/day/      │
│     /psap_id/           │
│       /call_id.wav      │
│                         │
│ Volume: 1.9M files/week │
│ Format: 8kHz, mono, WAV │
│ Retention: 7 years      │
│ Storage: 300TB/year     │
│ (compressed)            │
└──────────┬──────────────┘
           │
           │ Auto Loader
           │ (Detects new files)
           ▼
┌──────────────────────────────────────────┐
│     Databricks Auto Loader (Unity)       │
│     Structured Streaming Listener        │
│                                          │
│ • Incrementally discovers new files      │
│ • Avoids reprocessing (file tracking)    │
│ • Detects schema changes                 │
│ • Trigger: Every 5 minutes               │
│ • Output: Stream of file paths + metadata│
│                                          │
│ Managed by: Databricks Jobs Scheduler    │
└──────┬───────────────────────────────────┘
       │
       │ File metadata stream
       ▼
┌──────────────────────────────────────────────────────┐
│  Audio Validation & Metadata Extraction Pipeline    │
│  (Databricks Notebook / Job)                        │
│                                                     │
│ Input: S3 file path + WAV header                    │
│                                                     │
│ Validations:                                        │
│ ✓ WAV header integrity                             │
│ ✓ Duration check (10 sec < dur < 30 min)           │
│ ✓ Sample rate (8000 Hz expected)                    │
│ ✓ Channel mono (1 channel)                          │
│ ✓ No clipping/saturation                           │
│ ✓ No corrupted frames                              │
│                                                     │
│ Extractions:                                        │
│ • Audio duration (seconds)                          │
│ • Sample rate, bit depth                            │
│ • PSAP ID (from S3 path)                            │
│ • Call timestamp (from metadata)                    │
│ • Language detection (from audio)                   │
│ • Audio quality metrics (SNR, clipping %)           │
│                                                     │
│ Failures → Quarantine bucket + Alert                │
│                                                     │
│ Technology: Soundfile, Librosa, scipy               │
└──────┬───────────────────────────────────────────────┘
       │ Bronze layer ready
       ▼
```

### Real-Time Data Sources

```
┌─────────────────────────────────┐
│  2,000 PSAP CTI Feeds           │
│  (Active Calls - Real-Time)     │
│                                 │
│ • Call ID                        │
│ • Caller phone (masked)          │
│ • PSAP location                  │
│ • Timestamp                      │
│ • Audio stream (20ms frames)     │
│ • μ-law or linear PCM           │
│ • 8 kHz, mono                    │
│                                 │
│ Volume: ~2M concurrent calls    │
│ (100M/year ÷ 52 weeks ÷ 5 days) │
│ Peak: 2,000+ calls/minute       │
└──────┬──────────────────────────┘
       │
       │ Kafka ingestion
       ▼
┌──────────────────────────────┐
│   Apache Kafka Topic         │
│   Topic: 911_calls_stream    │
│                              │
│ • Partitioned by: call_id    │
│ • Replication factor: 3      │
│ • Retention: 24 hours        │
│ • Throughput: 100MB/sec peak │
│                              │
│ Message schema:              │
│ {call_id, psap_id, audio_    │
│  frame, frame_timestamp,     │
│  speaker_context}            │
└──────┬───────────────────────┘
       │
       │ Databricks Stream
       ▼
```

---

## LAYER 1: BRONZE LAYER (Raw & Immutable)

```
┌────────────────────────────────────────────────────────────────────┐
│                     BRONZE LAYER (Immutable)                       │
│              Raw Audio Files + Metadata (7-year retention)         │
└────────────────────────────────────────────────────────────────────┘

Three Bronze Tables:

Table B1: raw_audio_file_references
┌──────────────────────────────────────────────────────────────────┐
│ call_id | file_path | psap_id | call_timestamp | audio_duration  │
│ sample_rate | bit_depth | file_size | ingestion_ts | data_source │
│──────────────────────────────────────────────────────────────────│
│ 'c_2025010115030001' | 's3://voice/2025/01/01/psap_0042/...' │
│ 'psap_0042' | '2025-01-01 15:03:00' | 179.5 | 8000 | 16 | 2.8MB   │
│ '2025-01-01 15:04:00' | 'batch' | ...                           │
│ ... (100M rows/year = ~50GB)                                     │
└──────────────────────────────────────────────────────────────────┘
Partitioning: call_timestamp (YYYY/MM/DD)
Clustering: psap_id
Format: Delta (ACID transactions)
Compress: Gzip

Table B2: call_metadata
┌──────────────────────────────────────────────────────────────────┐
│ call_id | psap_id | psap_location | caller_phone_hash | duration │
│ dispatcher_id | repeat_caller_flag | call_type_initial | ...    │
│──────────────────────────────────────────────────────────────────│
│ 'c_2025010115030001' | 'psap_0042' | 'Denver, CO' | 'hash_...' │
│ 179.5 | 'dispatcher_287' | false | 'unknown' | ...              │
│ ... (100M rows/year)                                             │
└──────────────────────────────────────────────────────────────────┘
Partitioning: call_timestamp
Format: Delta
Compress: Snappy

Table B3: audio_quality_metrics
┌──────────────────────────────────────────────────────────────────┐
│ call_id | snr_db | clipping_percentage | dropout_frames | ...    │
│ frequency_bandwidth | audio_quality_score | validation_passed    │
│──────────────────────────────────────────────────────────────────│
│ 'c_2025010115030001' | 18.5 | 0.2 | 0 | 4500 | 92.0 | true     │
│ ... (100M rows/year)                                             │
└──────────────────────────────────────────────────────────────────┘
Partitioning: call_timestamp
Format: Delta
Compress: Snappy

Access Control: Unity Catalog
- Bronze layer: Restricted to engineers only
- Row-level security: PSAP data isolated
- Encryption: AES-256 at rest
- Audit: All access logged

Update Frequency:
- Batch: Auto Loader catches new files every 5 minutes
- Real-time: Kafka streams pushed to Bronze every 100ms
```

---

## LAYER 2: SILVER LAYER (Processed Features)

### Track A: Batch Processing (Daily/Weekly)

```
┌────────────────────────────────────────────────────────────────────┐
│              SILVER LAYER TRACK A: BATCH PROCESSING                │
│         Processed Features from Historical Audio Files              │
└────────────────────────────────────────────────────────────────────┘

Data Flow: Bronze → Feature Extraction (GPU) → Silver

Step 1: Load Audio from S3
┌──────────────────────────────┐
│ Spark Job (Batch)            │
│ Trigger: Daily at 6 AM       │
│ Interval: 24 hour files      │
│ Parallelism: 100 Spark tasks │
│ GPU per task: 1x NVIDIA A100 │
│                              │
│ Loads: Yesterday's 2M files  │
│ Size: ~200GB uncompressed    │
│ Duration: 30 minutes         │
└──────────┬───────────────────┘
           │
           ▼

Step 2: Acoustic Feature Extraction
┌────────────────────────────────────────────────────────────────┐
│ GPU-Accelerated Feature Extraction                            │
│ (Librosa + CREPE + Custom PyTorch)                            │
│                                                                │
│ Input: Raw WAV audio (3 min average)                          │
│ Frame size: 100ms (800 samples @ 8kHz)                        │
│ Frames per call: 1,800                                        │
│                                                                │
│ Extracted Features per frame:                                 │
│ ├─ MFCCs (13) - mel frequency cepstral coefficients          │
│ ├─ Spectral features (9):                                    │
│ │  - Centroid, Rolloff, Flux, Contrast, Flatness            │
│ │  - Chroma (mean, std)                                      │
│ ├─ Prosodic features (10):                                   │
│ │  - F0 (pitch), F0 std, F0 vibrato rate, F0 vibrato extent│
│ │  - Jitter, Shimmer, HNR, Breathiness, Creakiness         │
│ ├─ Voice quality (6):                                        │
│ │  - Vocal strain, Zero-crossing rate, RMS energy (dB)     │
│ │  - Silence flag, Voiced probability                       │
│ ├─ Audio quality (8):                                        │
│ │  - SNR, Background noise energy, Clipping flag             │
│ │  - Dropout flag, Dynamic range, Freq response flatness    │
│ │  - Noise type (detected), Noise intensity                 │
│ └─ Temporal (1):                                             │
│    - Temporal centroid (center of mass of energy)            │
│                                                                │
│ Total: 42 features per frame × 1,800 frames = 75,600 values  │
│ Per-frame storage: ~200 bytes (floats)                        │
│ Per-call storage: 360KB                                       │
│                                                                │
│ GPU Performance:                                              │
│ • 3-minute call: 200ms feature extraction                     │
│ • 100 calls parallel on 1 A100: 30 sec throughput            │
│ • Daily batch (2M calls / 100 streams): 11 hours             │
│                                                                │
│ Libraries:                                                     │
│ ├─ Librosa 0.10+ (MFCC, spectral, temporal)                  │
│ ├─ CREPE (pitch detection, more accurate than Librosa)       │
│ ├─ scipy.signal (spectral analysis, filtering)               │
│ ├─ numpy, torch (GPU acceleration)                           │
│ └─ soundfile (WAV I/O)                                        │
└────────┬─────────────────────────────────────────────────────┘
         │
         ▼

Output: SILVER Table S1 (Acoustic Feature Matrix)
┌────────────────────────────────────────────────────────────────┐
│ S1: acoustic_features_per_frame                               │
│                                                                │
│ call_id | frame_number | frame_start_ms | frame_end_ms |    │
│ mfcc_1..mfcc_13 | spectral_centroid | ... | noise_type |    │
│                                                                │
│ 'c_2025010115030001' | 0 | 0 | 100 | 150.2 | 180.5 | ... │
│ 'c_2025010115030001' | 1 | 100 | 200 | 145.1 | 175.2 | ... │
│ ... (1,800 rows per call × 2M calls = 3.6B rows/day)         │
│                                                                │
│ Storage: 3.6B rows × 400 bytes = 1.4TB/day = 42TB/month     │
│ Partitioning: call_id (1 partition = 1 call)                 │
│ Format: Parquet, uncompressed (speed over size)              │
│ Compression: None (MFCC already compressed representation)   │
│ Clustering: frame_number                                      │
│ Lifecycle: Keep 1 year, archive to Iceberg older data        │
│                                                                │
│ Downstream: All ML models use these features                 │
│ Update frequency: Daily batch (2M calls processed)           │
└────────────────────────────────────────────────────────────────┘

Step 3: Speaker Diarization
┌────────────────────────────────────────────────────────────────┐
│ Speaker Diarization (pyannote.audio v3)                        │
│                                                                │
│ Input: Raw audio (full 3-minute call)                         │
│ Model: Pre-trained pyannote-audio-3.0                         │
│ Task: Separate caller vs dispatcher                           │
│                                                                │
│ Process:                                                       │
│ • Load pre-trained model (on disk): 1GB                       │
│ • Run inference: 3-minute call → 15 seconds (GPU)             │
│ • Output: Speaker label per frame                             │
│ • Cluster: Merge adjacent frames of same speaker              │
│ • Result: Speaker segments (e.g., 0-30s: caller, 30-35s: ...) │
│                                                                │
│ Performance:                                                   │
│ • Accuracy on 2-speaker: ~85-90%                              │
│ • Accuracy on 3+ speakers: ~70-80%                            │
│ • 2M calls/day at 15 sec per call = ~8 hours (50 parallel GPU)│
│                                                                │
│ Challenge: Telephony audio is monophonic (mixed voice)       │
│ Solution: Use pre-trained on similar quality data             │
│           Optional fine-tuning if accuracy insufficient      │
└────────┬─────────────────────────────────────────────────────┘
         │
         ▼

Output: SILVER Table S2 (Diarization Results)
┌────────────────────────────────────────────────────────────────┐
│ S2: speaker_diarization_frames                                │
│                                                                │
│ call_id | frame_number | speaker_id | speaker_change | conf  │
│                                                                │
│ 'c_...' | 0 | 'speaker_0' | false | 0.95                    │
│ 'c_...' | 1 | 'speaker_0' | false | 0.93                    │
│ 'c_...' | 2 | 'speaker_1' | true | 0.88 ← speaker changed   │
│ ... (1,800 rows per call)                                    │
│                                                                │
│ Plus aggregates per call:                                    │
│ call_id | total_speakers | speaker_0_duration_ms | ...     │
│                                                                │
│ Storage: 3.6B rows/day = ~200GB/day                          │
│ Format: Parquet, snappy compression                          │
│ Partitioning: call_id                                         │
│ Lifecycle: 1 year retention                                   │
└────────────────────────────────────────────────────────────────┘

Step 4: Intelligent Transcription (Selective)
┌────────────────────────────────────────────────────────────────┐
│ Conditional Transcription Logic                               │
│                                                                │
│ Filter: Which calls to transcribe?                            │
│ IF high_risk_score > 0.7 THEN transcribe = TRUE              │
│ ELSE IF suicide_acoustic_markers_present THEN transcribe = T   │
│ ELSE IF medical_emergency_probable THEN transcribe_partial = T │
│ ELSE transcribe = FALSE                                        │
│                                                                │
│ Decision made from S1 features (acoustic markers)             │
│ → No transcription to decide on transcription ✓ (bootstrap)   │
│                                                                │
│ Transcription Engine: Azure Speech-to-Text                    │
│ ├─ Language: English (with multilingual fallback)             │
│ ├─ Endpoints: Telephony channel (optimized for 8kHz)          │
│ ├─ Profanity masking: Enabled                                 │
│ ├─ Confidence scores: Per-word                                │
│ ├─ Diarization: Yes (identify which speaker said what)        │
│ ├─ Language detection: Yes (confirm English)                  │
│ └─ Latency: ~3 seconds for 3-minute call (batch API)          │
│                                                                │
│ Estimated: ~30% of 100M calls qualify for transcription       │
│ = 30M calls × 3 min = 90M minutes                             │
│ Cost: 90M min × $0.02/min = $1.8M/year                       │
│                                                                │
│ Storage per transcript:                                       │
│ • 3-minute call ≈ 100-150 words                               │
│ • With metadata: ~2KB per call                                │
│ • 30M calls × 2KB = 60GB/year (compressed)                    │
│                                                                │
│ De-identification (PII Masking):                              │
│ • Named Entity Recognition: Identify persons, locations, SSN  │
│ • Pattern matching: Phone numbers, social security numbers   │
│ • Regex rules: Specific patterns for 911 (unit numbers, etc.) │
│ • Masking: Replace with [REDACTED_PERSON], [REDACTED_PHONE]  │
│ • Library: Presidio (Microsoft, open-source) or spaCy NER    │
│ • Accuracy: ~95% (some names/addresses might slip through)   │
│ • Manual review: 1% sample for quality assurance              │
│                                                                │
│ Audit Trail:                                                  │
│ • One-way hash of original value (for verification)           │
│ • Timestamp of masking operation                              │
│ • Can re-identify if authorized (court order, law enforcement) │
└────────┬─────────────────────────────────────────────────────┘
         │
         ▼

Output: SILVER Table S4 (Selective Transcription)
┌────────────────────────────────────────────────────────────────┐
│ S4: selective_transcripts                                      │
│                                                                │
│ call_id | transcription_type | transcript_text |               │
│ transcript_confidence | word_count | pii_detected |            │
│ pii_masked_transcript | masking_timestamp                     │
│                                                                │
│ 'c_...' | 'full' | 'Dispatcher: What...' |                  │
│ 0.92 | 148 | true | 'Dispatcher: What is [REDACTED_PERSON]...'│
│ '2025-01-01 15:05:00'                                         │
│                                                                │
│ 'c_...' | 'none' | NULL | NULL | 0 | false | NULL | NULL     │
│ ... (30M rows with transcript, 70M with NULL)                │
│                                                                │
│ Storage: 30M × 2KB = 60GB/year                                │
│ Format: Parquet, snappy                                       │
│ Partitioning: call_timestamp                                  │
│ Encryption: AES-256 (PII data at rest)                        │
│ Lifecycle: Keep 7 years per regulation                        │
└────────────────────────────────────────────────────────────────┘

Step 5: Speaker Characteristics
┌────────────────────────────────────────────────────────────────┐
│ Extract voice characteristics per speaker                      │
│ Input: Diarized segments from S2 + acoustic features from S1  │
│                                                                │
│ For each speaker segment:                                      │
│ • Gender classification (from formants, pitch range)           │
│ • Age group estimation (voice aging characteristics)           │
│ • Vocal tract length (physical characteristic)                 │
│ • Voice quality assessment (clear, hoarse, shaky, etc.)       │
│ • Emotional state estimate (calm, stressed, panicked)         │
│ • Speaker credibility (consistency across call)               │
│                                                                │
│ Libraries:                                                     │
│ • Gender: Pre-trained CNN on MFCC (85-90% accuracy)           │
│ • Age: Formant analysis + rule-based (60-75% accuracy)        │
│ • Vocal quality: HNR, jitter, shimmer rules (rule-based)      │
│                                                                │
│ Storage per speaker: ~500 bytes                                │
│ Per call (2 speakers avg): 1KB                                 │
│ 2M calls/day × 1KB = 2GB/day = 60GB/month                     │
└────────┬─────────────────────────────────────────────────────┘
         │
         ▼

Output: SILVER Table S3 (Speaker Characteristics)
┌────────────────────────────────────────────────────────────────┐
│ S3: speaker_characteristics                                   │
│                                                                │
│ call_id | speaker_id | gender_male_prob | gender_female_prob  │
│ age_group | vocal_tract_length_mm | voice_quality |           │
│ emotional_state_estimate | credibility_score                   │
│                                                                │
│ 'c_...' | 'speaker_0' | 0.15 | 0.85 | 'adult' | 150 |        │
│ 'clear' | 'stressed' | 0.82                                   │
│                                                                │
│ 'c_...' | 'speaker_1' | 0.92 | 0.08 | 'adult' | 180 |        │
│ 'controlled' | 'calm' | 0.95 ← dispatcher (professional)      │
│                                                                │
│ Storage: 2M calls/day × 2 speakers × 500B = 2GB/day          │
│ Format: Parquet, snappy                                       │
│ Partitioning: call_timestamp                                  │
│ Lifecycle: 1 year                                             │
└────────────────────────────────────────────────────────────────┘

Step 6: De-identification Verification
┌────────────────────────────────────────────────────────────────┐
│ Verify all PII is properly masked                             │
│ Create audit trail for compliance                             │
│                                                                │
│ Quality checks:                                                │
│ • Spot check 1% of masked transcripts for missed PII          │
│ • Verify one-way hashing works (can't reverse)                │
│ • Ensure audit trail complete (who, what, when)               │
│ • Test re-identification (authorized access works)            │
│                                                                │
│ Storage: Audit trail table                                     │
└────────┬─────────────────────────────────────────────────────┘
         │
         ▼

Output: SILVER Table S5 (De-identification Audit Trail)
┌────────────────────────────────────────────────────────────────┐
│ S5: deidentification_audit_trail                              │
│                                                                │
│ call_id | pii_field_type | original_value_hash |              │
│ masking_timestamp | masking_rule | confidence |               │
│ unmasked_authorized_user | unmasked_timestamp | reason        │
│                                                                │
│ 'c_...' | 'person_name' | 'hash_abc123...' |                │
│ '2025-01-01 15:05:00' | 'NER_rule_v2' | 0.98 |              │
│ NULL | NULL | NULL ← Not yet unmasked                        │
│                                                                │
│ 'c_...' | 'phone_number' | 'hash_def456...' |               │
│ '2025-01-01 15:05:10' | 'regex_phone' | 0.99 |              │
│ 'officer_jenkins' | '2025-01-01 15:10:00' | 'law_enforcement'│
│                                                                │
│ Storage: ~1KB per call                                        │
│ Format: Parquet, encrypted                                    │
│ Partitioning: call_timestamp                                  │
│ Access: Restricted to compliance/audit team                   │
│ Lifecycle: 10 years (longer than call data for audit)         │
└────────────────────────────────────────────────────────────────┘

Silver Layer Summary (Batch Track):
- Input: 2M audio files/day from Bronze
- Output: 5 tables (S1-S5) with 74+ features
- GPU compute: 50 A100 GPUs, 12 hours/day batch job
- Storage: ~50GB/day = 1.5TB/month = 18TB/year
- Cost: ~$3K/day compute + $150/month storage = ~$1.2M/year
- Quality: Validated with 1% human spot-check
```

### Track B: Real-Time Processing (Streaming)

```
┌────────────────────────────────────────────────────────────────────┐
│          SILVER LAYER TRACK B: REAL-TIME STREAMING                 │
│      Live Feature Extraction During Active Calls (100ms latency)    │
└────────────────────────────────────────────────────────────────────┘

Data Flow: Kafka Stream → Real-Time Feature Extraction → Silver

Streaming Topology:

Kafka Topic
(911_calls_stream)
        │
        │ 20ms audio frames (160 samples @ 8kHz)
        │ 2,000+ concurrent calls
        │
        ▼
┌────────────────────────────────────┐
│ Databricks Structured Streaming    │
│ withWatermark("eventTime", "30s")  │
│                                    │
│ Processing:                        │
│ • Sliding window: 100ms (5 frames) │
│ • Slide interval: 20ms (1 frame)   │
│ • Ensures 5 frames overlap         │
│ • Triggers on every new frame      │
│                                    │
│ Output: Feature vector every 100ms │
│ Latency: 100ms end-to-end          │
│ (input lag + processing + output)  │
└────────┬───────────────────────────┘
         │
         ▼

┌────────────────────────────────────────────────────────────────┐
│ Real-Time Acoustic Feature Extraction (Streaming)              │
│                                                                │
│ Every 20ms: 1 new frame arrives                               │
│ Window: Last 100ms (5 frames buffered)                        │
│                                                                │
│ Extract Features (fast, subset of batch):                     │
│ ├─ MFCC (13) - pre-computed once, reuse                      │
│ ├─ RMS Energy (1) - calculate per window                     │
│ ├─ F0 pitch (1) - fast pitch extraction                       │
│ ├─ Zero-crossing rate (1) - trivial compute                  │
│ ├─ Voice probability (1) - simple classifier                 │
│ ├─ SNR estimate (1) - noise level                             │
│ ├─ Spectral centroid (1) - frequency center                   │
│ └─ Silence flag (1) - speech/silence decision                 │
│                                                                │
│ Total: ~20 features per 100ms window (faster than batch)      │
│ (Batch extracts 42 features; streaming extracts 20)           │
│                                                                │
│ Compute: <5ms per window (CPU, no GPU needed)                 │
│ Framework: Faust (for stream processing)                      │
│ or: Kafka Streams (if non-Databricks)                         │
│                                                                │
│ Implementation:                                                │
│ ```python                                                      │
│ streaming_df = spark.readStream                               │
│   .format("kafka")                                             │
│   .option("kafka.bootstrap.servers", ...)                     │
│   .option("subscribe", "911_calls_stream")                    │
│   .load()                                                      │
│                                                                │
│ windowed_df = streaming_df.groupBy(                           │
│   col("call_id"),                                              │
│   window(col("frame_timestamp"), "100ms", "20ms")             │
│ ).agg(                                                         │
│   compute_mfcc(collect_list("audio_frame")),                  │
│   mean(col("energy")).alias("rms_energy_mean"),               │
│   ... more aggs                                                │
│ )                                                              │
│ ```                                                            │
│                                                                │
│ Throughput:                                                    │
│ • 2,000 concurrent calls                                       │
│ • Each call: 50 frames/sec (20ms windows)                     │
│ • Total: 100K frames/sec = 5M frames/min                      │
│ • Each frame: 20 features × 8 bytes = 160 bytes               │
│ • Data rate: 16GB/sec peak (compressed in Kafka)              │
│                                                                │
│ CPU: 2 compute clusters, 10 workers each, 4-core each         │
│      = 80 cores total for streaming                           │
│ GPU: Not needed (features are cheap to compute)               │
│                                                                │
│ Infra cost: ~$2K/day ($60K/month) for 24/7 streaming          │
└────────┬─────────────────────────────────────────────────────┘
         │
         ▼

Output: Kafka Topic (Streaming Feature Vector)
┌────────────────────────────────────────────────────────────────┐
│ Kafka Topic: 911_features_stream                               │
│                                                                │
│ Message (per 100ms window):                                    │
│ {                                                               │
│   "call_id": "c_2025010115030001",                            │
│   "window_end_timestamp": "2025-01-01T15:03:00.100Z",         │
│   "mfcc": [150.2, 180.5, 145.1, ...],                         │
│   "rms_energy_db": 65.3,                                      │
│   "f0_hz": 125.0,                                              │
│   "voice_probability": 0.95,                                   │
│   "snr_db": 18.5,                                              │
│   "spectral_centroid": 2000.0,                                │
│   "silence_flag": false,                                       │
│   ... (20 features total)                                     │
│ }                                                               │
│                                                                │
│ Partitioning: call_id (all windows of same call go to one p.) │
│ Retention: 24 hours (full calls typically 3 min)              │
│ Compression: Snappy (reduces network bandwidth)               │
│ Replication: 3x (for fault tolerance)                         │
│                                                                │
│ Message rate:                                                  │
│ • 2,000 calls × 10 messages/sec = 20,000 msg/sec             │
│ • Each message: ~400 bytes                                     │
│ • Throughput: 8MB/sec sustained                               │
└────────────────────────────────────────────────────────────────┘

Streaming Real-Time Statistics (per call):
┌────────────────────────────────────────────────────────────────┐
│ Computed every 500ms (for agent dashboard update):            │
│                                                                │
│ Aggregates over last 30 seconds of call:                      │
│ • Average energy (current stress proxy)                        │
│ • Pitch trend (rising/falling)                                │
│ • Speech rate trend                                            │
│ • Silence duration accumulation                               │
│ • Voice stability (jitter/shimmer)                             │
│                                                                │
│ Usage: Feed into real-time risk scoring (Layer 4)             │
└────────────────────────────────────────────────────────────────┘
```

---

## LAYER 3: FEATURE ENGINEERING & AGGREGATION

```
┌────────────────────────────────────────────────────────────────────┐
│            LAYER 3: FEATURE ENGINEERING (Aggregation)              │
│    Convert per-frame features into call-level decision inputs      │
└────────────────────────────────────────────────────────────────────┘

Track A: Batch Feature Aggregation (Daily)
┌─────────────────────────────────┐
│ Input:                          │
│ • S1 (1,800 per-frame features) │
│ • S2 (Diarization info)         │
│ • S3 (Speaker characteristics)  │
│ • S4 (Selective transcript)     │
│                                 │
│ Process: SQL/Spark aggregation  │
│ Logic: Per-frame → Call-level   │
│ Spark job: 1 hour (2M calls)    │
│                                 │
│ Output:                         │
│ • F1 (Call-level features)      │
│ • F2 (Risk scores)              │
└─────────────────────────────────┘
           │
           ▼

┌──────────────────────────────────────────────────────────────────────┐
│ F1: CALL-LEVEL AGGREGATED FEATURES (1 row per call)                 │
│                                                                      │
│ call_id | call_duration_seconds | active_speech_duration | ...      │
│                                                                      │
│ Computed Aggregates (from per-frame S1):                            │
│                                                                      │
│ Duration & Timing (10 features):                                    │
│ • call_duration_seconds: Total length                              │
│ • active_speech_duration: Sum of non-silence frames                │
│ • total_silence_duration: Sum of silence frames                    │
│ • speech_to_silence_ratio: Active / (active + silence)             │
│ • longest_silence_duration: Max silence segment                    │
│ • num_silence_segments: Count of silence periods                   │
│ • silence_segment_avg_duration: Mean silence length                │
│ • silence_segment_std_duration: Std dev of silence                 │
│ • response_latency_avg: Avg time to respond (from diarization)     │
│ • turn_count: Number of speaker changes                            │
│                                                                      │
│ Pitch / Prosodic (10 features):                                     │
│ • pitch_mean_hz: Average F0 across all voiced frames               │
│ • pitch_std_hz: Variability of pitch                               │
│ • pitch_min_hz: Lowest frequency                                    │
│ • pitch_max_hz: Highest frequency                                   │
│ • pitch_range_hz: Max - min                                        │
│ • pitch_slope_hz_per_sec: Trend (rising/falling)                   │
│ • pitch_contour_type: STRING - 'rising', 'falling', 'flat'        │
│ • vocal_vibrato_presence: % of frames with vibrato                 │
│ • intonation_question_probability: Does speaker sound uncertain?   │
│ • articulation_rate_wpm: Words per minute estimate                 │
│                                                                      │
│ Energy / Loudness (6 features):                                     │
│ • energy_mean_db: Average loudness                                  │
│ • energy_std_db: Loudness variability                               │
│ • energy_min_db: Quietest                                           │
│ • energy_max_db: Loudest                                            │
│ • energy_dynamic_range_db: Max - min                                │
│ • rms_loudness_sone: Perceptual loudness                            │
│                                                                      │
│ Voice Quality (6 features):                                         │
│ • harmonic_to_noise_ratio_mean_db: Periodicity / noise ratio      │
│ • jitter_mean_percent: Pitch stability variation                   │
│ • shimmer_mean_percent: Amplitude stability variation              │
│ • breathiness_mean_ratio: Aspiration / voicing ratio               │
│ • creakiness_mean_score: Low-freq noise indicator                  │
│ • vocal_strain_mean_indicator: Voice quality degradation           │
│                                                                      │
│ Speaker Diarization (8 features, from S2):                         │
│ • num_distinct_speakers: Count (typically 2)                       │
│ • speaker_0_duration_seconds: Caller speaking time                 │
│ • speaker_1_duration_seconds: Dispatcher speaking time             │
│ • speaker_0_percentage: Proportion of call                         │
│ • speaker_1_percentage: Proportion of call                         │
│ • dominant_speaker: 'speaker_0' or 'speaker_1'                    │
│ • speech_overlap_duration_seconds: Both talking simultaneously      │
│ • speech_overlap_percentage: Overlap / total                       │
│                                                                      │
│ Audio Quality (6 features):                                         │
│ • snr_mean_db: Signal-to-noise ratio                               │
│ • snr_min_db: Worst SNR segment                                    │
│ • background_noise_type: STRING - 'traffic', 'siren', 'clean'     │
│ • clipping_percentage: % of frames saturated                       │
│ • dropout_frames_count: Missing audio segments                     │
│ • audio_quality_score: 0-100 overall score                         │
│                                                                      │
│ Emotional/Behavioral Composites (10 features):                     │
│ • stress_level_score: 0-100 (pitch↑ + energy↑ + rate↑ + jitter↑)│
│ • urgency_index: 0-100 (speech_rate + pitch + energy + !pause)    │
│ • panic_indicators_present: BOOLEAN                                 │
│ • arousal_level: 0-100 (energy + pitch + rate)                    │
│ • emotional_stability: 0-100 (consistency of features)             │
│ • confidence_level: 0-100 (steady pitch + controlled energy)       │
│ • cooperation_level: 0-100 (engagement with dispatcher)            │
│ • sentiment_tone: STRING - 'positive', 'negative', 'neutral'       │
│ • negative_tone_probability: 0-1                                    │
│ • desperation_indicator: 0-1 (proxy for crisis state)              │
│                                                                      │
│ Environmental Context (4 features):                                 │
│ • call_origin_acoustic_type: 'indoor', 'outdoor', 'vehicle', ...   │
│ • background_noise_intensity: 0-1 (how loud is background)        │
│ • siren_detected: BOOLEAN                                           │
│ • alarm_detected: BOOLEAN                                           │
│                                                                      │
│ Special Indicators (5 features):                                    │
│ • breathing_difficulty_score: 0-1 (labored breathing)              │
│ • pain_response_score: 0-1 (vocal pain expression)                 │
│ • call_coherence_score: 0-1 (logical consistency)                  │
│ • repeat_caller_flag: BOOLEAN                                       │
│ • repeat_caller_count_past_year: INT                               │
│                                                                      │
│ Total: 74 aggregated features per call                             │
│                                                                      │
│ Storage per call: ~1.5KB (74 floats + metadata)                    │
│ 100M calls/year: 150GB/year                                        │
│                                                                      │
│ Partitioning: call_timestamp (YYYY/MM/DD)                          │
│ Clustering: psap_id, stress_level_score                            │
│ Format: Delta (fast reads for ML)                                   │
│ Compression: Snappy                                                 │
│ Lifecycle: 3 years (keep for trend analysis)                        │
│                                                                      │
│ Example row:                                                        │
│ call_id: 'c_2025010115030001'                                      │
│ call_duration_seconds: 179.5                                       │
│ active_speech_duration: 145.2                                      │
│ stress_level_score: 78.3 ← HIGH STRESS                            │
│ urgency_index: 82.1 ← URGENT                                      │
│ breathing_difficulty_score: 0.65 ← MEDICAL POSSIBLE                │
│ pain_response_score: 0.52 ← SOME PAIN INDICATED                   │
│ negative_tone_probability: 0.88 ← NEGATIVE EMOTIONAL STATE         │
│ desperation_indicator: 0.71 ← POSSIBLE CRISIS                      │
│ num_distinct_speakers: 2                                           │
│ speaker_0_percentage: 55.2 (caller spoke most)                     │
│ speaker_1_percentage: 44.8 (dispatcher)                            │
│ dispatcher_empathy_score: 89.0 (good) ← QUALITY METRIC             │
│ psap_id: 'psap_0042'                                               │
│ psap_location: 'Denver, CO'                                        │
│ call_timestamp: '2025-01-01 15:03:00'                              │
└──────────────────────────────────────────────────────────────────────┘

           │
           ▼

┌──────────────────────────────────────────────────────────────────────┐
│ F2: RISK SCORE FEATURES (Risk matrices from F1)                      │
│                                                                      │
│ call_id | suicide_risk_score | medical_emergency_score | ...        │
│                                                                      │
│ These are ML model outputs (see Layer 4 for models)                 │
│                                                                      │
│ Suicide Risk Detection (5 features):                                │
│ • suicide_risk_score: 0-100 (primary output)                       │
│ • suicide_ideation_markers: ARRAY<STRING> (which patterns found)   │
│ • vocal_desperation_score: 0-1 (urgency/panic in voice)            │
│ • emotional_distress_magnitude: 0-1 (emotional intensity)          │
│ • intervention_severity: STRING - 'critical', 'high', 'moderate'   │
│                                                                      │
│ Medical Emergency Risk (5 features):                                │
│ • medical_emergency_probability: 0-1                                │
│ • breathing_difficulty_probability: 0-1                             │
│ • chest_pain_probability: 0-1                                       │
│ • unconsciousness_risk_probability: 0-1                             │
│ • overdose_risk_probability: 0-1                                    │
│                                                                      │
│ Violence & Safety Risk (5 features):                                │
│ • violence_risk_score: 0-1                                          │
│ • intimate_partner_violence_probability: 0-1                        │
│ • child_abuse_probability: 0-1                                      │
│ • weapon_threat_probability: 0-1                                    │
│ • duress_indicator_score: 0-1 (is caller being threatened?)         │
│                                                                      │
│ Mental Health Risk (4 features):                                    │
│ • mental_health_crisis_probability: 0-1                             │
│ • depression_indicators_score: 0-1                                  │
│ • anxiety_indicators_score: 0-1                                     │
│ • psychosis_indicators_score: 0-1                                   │
│                                                                      │
│ Call Classification (2 features):                                   │
│ • call_type_predicted: STRING - 'police', 'medical', 'ems', etc.   │
│ • call_type_confidence: 0-1 (how sure are we?)                     │
│                                                                      │
│ Quality & Dispatch (6 features):                                    │
│ • dispatcher_empathy_score: 0-100                                   │
│ • dispatcher_stress_level: 0-100                                    │
│ • de_escalation_effectiveness: 0-1 (did caller stress decrease?)   │
│ • caller_stress_at_start: 0-100                                     │
│ • caller_stress_at_end: 0-100                                       │
│ • stress_reduction_percentage: 0-100 ((start-end)/start)           │
│                                                                      │
│ Overall Confidence (2 features):                                    │
│ • overall_model_confidence: 0-1 (average confidence of all models) │
│ • data_quality_confidence: 0-1 (how reliable are input features?)  │
│                                                                      │
│ Storage per call: ~2KB                                              │
│ Format: Delta                                                       │
│ Partitioning: call_timestamp                                        │
│ Clustering: call_type_predicted, suicide_risk_score                │
│ Lifecycle: 3 years                                                  │
│                                                                      │
│ Example row (same call as F1):                                      │
│ call_id: 'c_2025010115030001'                                      │
│ suicide_risk_score: 72.3 ← HIGH RISK (needs intervention)         │
│ medical_emergency_probability: 0.58 ← POSSIBLE MEDICAL             │
│ call_type_predicted: 'mental_health'                               │
│ call_type_confidence: 0.85                                          │
│ violence_risk_score: 0.15 ← LOW VIOLENCE RISK                      │
│ overall_model_confidence: 0.81 ← FAIRLY CONFIDENT                  │
│ dispatcher_empathy_score: 89.0 ← GOOD HANDLING                     │
│                                                                      │
│ This call would trigger: HIGH PRIORITY ALERT with                  │
│ "Suspected suicide ideation - activate crisis protocol"            │
└──────────────────────────────────────────────────────────────────────┘

Track B: Real-Time Call Accumulation (every 500ms)
┌────────────────────────────────────────────────────────────────┐
│ During call (real-time):                                        │
│ • Features from 20 frames (400ms) accumulated                   │
│ • Aggregate every 500ms for serving                             │
│ • Cumulative statistics (not reset per window)                  │
│                                                                │
│ Example: At 30-second mark of call:                            │
│ • Average stress: 65.0 (so far)                                │
│ • Max stress observed: 78.5                                     │
│ • Trend: INCREASING (stress rising over time)                  │
│ • Last 5 seconds: 75.2 (current state)                         │
│                                                                │
│ These accumulated stats feed into real-time risk scoring       │
│ (next layer) every 500ms                                       │
└────────────────────────────────────────────────────────────────┘
```

---

## LAYER 4: MACHINE LEARNING MODELS

```
┌────────────────────────────────────────────────────────────────────┐
│             LAYER 4: ML MODEL TRAINING & SERVING                   │
│       Databricks MLflow + Model Registry + Model Serving            │
└────────────────────────────────────────────────────────────────────┘

Architecture Overview:
┌──────────────────────────────────────────────────────────────────┐
│                     MLflow Model Registry                        │
│                                                                  │
│ Models stored with full lineage, versions, and metadata          │
│                                                                  │
│ M1: Feature Extraction (Pre-trained, no training)               │
│     ├─ Librosa (MFCC, spectral) - v0.10.2                      │
│     ├─ CREPE (pitch detection) - v0.0.14                       │
│     ├─ Pyannote Audio (diarization) - v3.0                     │
│     └─ VAD (voice activity detection) - webrtcvad              │
│                                                                  │
│ M2: Pre-trained Models (Fine-tune optional)                     │
│     ├─ Azure Speech-to-Text (STT)                              │
│     ├─ Gender/Age classifiers                                   │
│     └─ NER (Named Entity Recognition for PII)                   │
│                                                                  │
│ M3: Domain-Specific Models (Require training):                  │
│     ├─ M3.1: Call Type Classifier (6 classes)                  │
│     │         Status: Production, Version 12                    │
│     │         Accuracy: 0.87 (macro F1)                         │
│     ├─ M3.2: Suicide Risk Classifier (binary)                  │
│     │         Status: Staging, Version 5                        │
│     │         Accuracy: 0.92 (F1, threshold 0.7)                │
│     ├─ M3.3: Medical Emergency Classifier (binary)              │
│     │         Status: Production, Version 8                     │
│     │         Accuracy: 0.89                                    │
│     ├─ M3.4: Violence Risk Classifier (binary)                  │
│     │         Status: Production, Version 3                     │
│     │         Accuracy: 0.86                                    │
│     ├─ M3.5: Mental Health Crisis Classifier (multi-class)      │
│     │         Status: Production, Version 6                     │
│     │         Accuracy: 0.79 (weighted F1)                      │
│     ├─ M3.6: Stress Level Regressor (continuous)                │
│     │         Status: Production, Version 9                     │
│     │         Pearson R: 0.88 (correlation with human raters)   │
│     ├─ M3.7: Dispatcher Empathy Scorer (continuous)             │
│     │         Status: Production, Version 4                     │
│     │         RMSE: 7.2 points                                  │
│     └─ M3.8: Repeat Caller Escalation (anomaly detection)       │
│             Status: Staging, Version 2                          │
│             Precision: 0.94, Recall: 0.76                       │
│                                                                  │
│ Model Versioning:                                                │
│ • Dev → Staging → Production → Archived                          │
│ • Automatic rollback if metrics degrade                          │
│ • A/B testing framework (5% new, 95% champion)                   │
│ • Weekly retrain + evaluation                                    │
└──────────────────────────────────────────────────────────────────┘

Training Pipeline (Weekly Batch):
┌──────────────────────────────────────────────────────────────────┐
│ Trigger: Every Sunday 2:00 AM (low-traffic)                    │
│ Duration: 2-4 hours                                             │
│ Compute: 2x A100 GPU, 256GB RAM, 8 CPU cores                   │
│                                                                  │
│ Step 1: Data Preparation (30 min)                              │
│ Input:  F1 aggregated features (last 3 months)                 │
│         = ~75M calls with ground-truth labels                  │
│ Process:                                                        │
│ • Pull from Feature Store (F1 table)                            │
│ • Merge with labels from:                                       │
│   - Human-rated labels (500/week = 6K/3 months)                │
│   - PSAP dispatcher feedback (weak labels, 50M calls)           │
│   - Outcome verification (automated from dispatch data)         │
│ • Handle class imbalance (e.g., 0.5% suicide calls)             │
│   - Use SMOTE for oversampling                                  │
│   - Use class_weight parameter in models                        │
│ • Feature normalization (StandardScaler, fit on train data)      │
│ • Train/Val/Test split: 70% / 15% / 15%                        │
│                                                                  │
│ Step 2: Model Training (90 min, models 1-8 in parallel)        │
│                                                                  │
│ For M3.1: Call Type Classifier                                 │
│ ├─ Algorithm: XGBoost (gradient boosting)                       │
│ ├─ Input: F1 features (74 values) + optional transcript        │
│ ├─ Output: Probability distribution over 6 classes             │
│ ├─ Hyperparams: max_depth=8, learning_rate=0.1, n_estimators.. │
│ ├─ Regularization: L2 (lambda=1.0)                             │
│ ├─ Training time: 30 minutes on A100                           │
│ ├─ Metrics:                                                     │
│ │  - Macro F1: 0.87                                             │
│ │  - Per-class precision (detect medical without false alerts)  │
│ │  - ROC-AUC for each class                                     │
│ └─ Output: Model artifact saved in MLflow                       │
│                                                                  │
│ For M3.2: Suicide Risk Classifier (most critical)               │
│ ├─ Algorithm: Ensemble (RF + Neural Network)                    │
│ ├─ Input: F1 features (stress, desperation, emotional)         │
│ ├─ Output: Risk score 0-100 + class (high/medium/low/no-risk)  │
│ ├─ Class weights: weight_low=1.0, weight_medium=10.0,          │
│ │                 weight_high=100.0 (heavily penalize false neg)│
│ ├─ Training:                                                     │
│ │  - Random Forest: 500 trees, max_depth=12                    │
│ │  - Neural Network: 2 hidden layers (64 → 32), dropout 0.5    │
│ │  - Ensemble: Average predictions from both                    │
│ ├─ Threshold tuning:                                            │
│ │  - Sensitivity vs Specificity trade-off                      │
│ │  - We want high sensitivity (catch most suicides)            │
│ │  - Accept some false positives (better safe)                 │
│ │  - Chosen threshold: 0.70 (achieves ~95% sensitivity)        │
│ ├─ Metrics:                                                     │
│ │  - Sensitivity: 0.95 (catch 95% of actual suicides)          │
│ │  - Specificity: 0.85 (avoid false alarms to 85% of non-suic) │
│ │  - Precision: 0.25 (even with threshold, some false positives)│
│ │  - F1: 0.40 (low due to class imbalance, but high sensitivity)│
│ ├─ Why low F1? Suicide is so rare (0.5%) that even with 95% of │
│ │  suicides caught, we get many false positives. Better to     │
│ │  over-flag and let dispatcher judge than miss a suicide.     │
│ └─ Training time: 45 minutes on A100                           │
│                                                                  │
│ [Continue similarly for M3.3-M3.8...]                          │
│                                                                  │
│ Step 3: Cross-Validation (30 min)                              │
│ • 5-fold cross-validation on training data                      │
│ • Report mean ± std of metrics across folds                     │
│ • Check for overfitting (if train >> validation, overfit)       │
│                                                                  │
│ Step 4: Validation on Hold-Out Test Set (15 min)               │
│ • Evaluate each model on 15% hold-out test set                 │
│ • Compute final metrics (Precision, Recall, F1, AUC)            │
│ • Compare to previous champion model:                           │
│   - If metrics better: Register as "Staging"                    │
│   - If metrics worse: Archive, keep champion in production      │
│ • Log all metrics in MLflow Experiments tab                     │
│                                                                  │
│ Step 5: Model Promotion (Manual)                               │
│ • Data scientist reviews validation results                     │
│ • If confident: Manual button-click to promote Staging → Prod   │
│ • Automatic: Old model stops serving, new one starts            │
│ • Automatic: Decision logged in audit trail                     │
│                                                                  │
│ Compute Cost:                                                    │
│ • 2x A100 GPU: $2/hour × 4 hours = $8                          │
│ • 256GB RAM + compute: $5/hour × 4 = $20                        │
│ • Total per week: $28                                            │
│ • Per year: $28 × 52 = $1,456                                   │
│ • Minimal cost relative to inference and data                   │
└──────────────────────────────────────────────────────────────────┘

Inference Pipeline: REAL-TIME (Sub-100ms)
┌──────────────────────────────────────────────────────────────────┐
│ Serving Layer: Databricks Model Serving Endpoints                │
│                                                                  │
│ During active call (real-time):                                 │
│                                                                  │
│ 1. Features Accumulated (every 500ms)                           │
│    Input: Streaming audio features (from Silver Layer Track B)  │
│    Features accumulated: 74 aggregated values (F1-like)         │
│    Cumulative max/min/avg over call duration so far             │
│                                                                  │
│ 2. Feature Vector Ready                                         │
│    Size: 74 floats = 296 bytes                                  │
│                                                                  │
│ 3. Parallel Model Inference                                     │
│    (All models score in parallel, not sequential)               │
│                                                                  │
│    [Feature Vector]                                             │
│         │                                                        │
│         ├─→ M3.1 (Call Type) ──→ 0.92 medical, 0.05 police      │
│         ├─→ M3.2 (Suicide Risk) ──→ 72.3 (HIGH)                 │
│         ├─→ M3.3 (Medical Emergency) ──→ 0.58 probability       │
│         ├─→ M3.4 (Violence Risk) ──→ 0.15 (low)                 │
│         ├─→ M3.5 (Mental Health) ──→ 0.88 crisis probability    │
│         ├─→ M3.6 (Stress Level) ──→ 78.0 (high stress)          │
│         ├─→ M3.7 (Dispatcher Empathy) ──→ 85.0 (good)           │
│         └─→ M3.8 (Repeat Caller Risk) ──→ 0.12 (not escalating) │
│                                                                  │
│ 4. Ensemble Aggregation                                         │
│    Weighted combination:                                        │
│    overall_risk = (                                             │
│      0.30 * suicide_risk_score/100 +                            │
│      0.25 * medical_emergency_probability +                     │
│      0.20 * violence_risk_score +                               │
│      0.15 * mental_health_probability +                         │
│      0.10 * stress_level_score/100                              │
│    ) × average_model_confidence                                 │
│                                                                  │
│    = (0.30 * 0.72 + 0.25 * 0.58 + 0.20 * 0.15 + ...)          │
│    = 0.51 (moderate-high risk)                                  │
│                                                                  │
│ 5. Recommendation Generation                                    │
│    IF suicide_risk > 0.70:                                      │
│      recommendation = "HIGH SUICIDE RISK - Activate crisis      │
│                       de-escalation protocol. Mental health     │
│                       specialist should be on standby."         │
│    IF medical_emergency > 0.60:                                 │
│      recommendation_add = "Possible medical emergency.          │
│                            Dispatch EMS as precaution."         │
│    IF overall_risk > 0.60 AND confidence < 0.70:                │
│      recommendation_add = "Low confidence prediction.           │
│                            Verify with caller directly."        │
│                                                                  │
│ 6. Confidence & Explanation                                     │
│    confidence_score = 0.81 (how much to trust?)                 │
│    explanation = "High score due to: vocal desperation (0.85) + │
│                   emotional distress (0.82) + urgency (0.79)"   │
│                                                                  │
│ 7. Update Agent Dashboard                                       │
│    Send to dispatcher terminal via WebSocket:                   │
│    {                                                             │
│      "call_id": "c_...",                                        │
│      "timestamp": "2025-01-01T15:03:30.500Z",                  │
│      "overall_risk_score": 72.3,                                │
│      "risk_level": "HIGH",                                       │
│      "primary_risk": "SUICIDE",                                 │
│      "secondary_risks": ["MEDICAL", "MENTAL_HEALTH"],           │
│      "recommendation": "...",                                    │
│      "confidence": 0.81,                                         │
│      "suggested_actions": [                                     │
│        "Use calm, reassuring tone",                             │
│        "Ask about support systems",                             │
│        "Keep them talking",                                     │
│        "Have mental health team on standby"                     │
│      ]                                                           │
│    }                                                             │
│                                                                  │
│ Latency SLA:                                                     │
│ • Feature accumulation: 500ms                                    │
│ • Model inference: <50ms (parallel on GPU)                      │
│ • Dashboard update: <50ms (network)                             │
│ • Total: 100-150ms (target: <500ms)                             │
│                                                                  │
│ Deployment:                                                      │
│ • Databricks Model Serving: Auto-scales 5-50 replicas           │
│ • GPU inference: 1x T4 GPU per replica (cost-optimized)         │
│ • Fallback: If model fails, use heuristic rules (backup logic)  │
│ • A/B testing: 5% calls → new model (Staging), 95% → champion  │
│ • Monitoring: Latency, confidence, predictions logged           │
│                                                                  │
│ Cost:                                                            │
│ • 10 replicas × 1 T4 GPU × $0.35/hour = $3.50/hour             │
│ • 24/7 × 365: $30,660/year (high cost, but critical path)      │
└──────────────────────────────────────────────────────────────────┘

Inference Pipeline: BATCH (Offline Daily)
┌──────────────────────────────────────────────────────────────────┐
│ Batch Inference (Daily, Off-Peak)                               │
│                                                                  │
│ Trigger: Daily at 5:00 AM                                       │
│ Input: All calls from previous day (2M calls from F1 table)     │
│ Process:                                                         │
│ • Load F1 features (2M × 74 values)                             │
│ • Run through all 8 models (GPU batch mode, not real-time)      │
│ • Output: Risk scores for all 2M calls                          │
│ • Store in GOLD layer (G2: Call Summary)                        │
│ • Generate daily PSAP reports (G3: Regional Aggregates)         │
│                                                                  │
│ Performance:                                                     │
│ • 2M calls × 50ms per call = 100K seconds = 27.7 hours          │
│ • With 2x A100 GPU batch processing: 3.5 hours                  │
│ • Cost: 3.5 hours × 2 A100 = $7                                 │
│                                                                  │
│ Fallback: If real-time model unavailable, use batch results    │
└──────────────────────────────────────────────────────────────────┘
```

---

## LAYER 5: GOLD LAYER (Ready for Serving)

```
┌────────────────────────────────────────────────────────────────────┐
│           LAYER 5: GOLD LAYER (Agent-Ready Output)                │
│          Real-time serving tables for dispatcher dashboard         │
└────────────────────────────────────────────────────────────────────┘

Table G1: Current Call State (Real-Time, Updated every 500ms)
┌────────────────────────────────────────────────────────────────┐
│ call_id | current_timestamp | frames_processed | call_elapsed  │
│ suicide_risk_score_latest | medical_emergency_score_latest |  │
│ violence_risk_score_latest | overall_risk_score_latest |      │
│ suicide_risk_trend | overall_risk_trend | risk_trajectory |   │
│ primary_recommendation | secondary_recommendations |           │
│ urgency_level | communication_style | de_escalation_tips |    │
│ caller_stress_level_current | dispatcher_stress_level_current │
│ caller_emotional_state | overall_model_confidence | ...        │
│                                                                │
│ 'c_2025010115030001' | '2025-01-01T15:03:30.500Z' |           │
│ 300 | 30.5 |                                                  │
│ 72.3 | 0.58 | 0.15 | 0.52 |                                   │
│ 'increasing' | 'increasing' | 'escalating' |                 │
│ 'HIGH SUICIDE RISK - Activate crisis protocol' |              │
│ ['MEDICAL EMERGENCY POSSIBLE'] |                             │
│ 'critical' | 'Use calm, reassuring tone' |                   │
│ ['Ask about support systems', 'Keep them talking'] |          │
│ 75.2 | 42.1 | 'panicked' | 0.81 | ...                        │
│                                                                │
│ Storage: Real-time Delta Live Table                           │
│ Partitioning: None (single table, all active calls)           │
│ Update frequency: Every 500ms during call                     │
│ TTL: After call ends, move to G2 (Call Summary)               │
│ Access: Streaming → Agent dashboard via WebSocket/REST API    │
│ Performance: <100ms end-to-end latency requirement            │
└────────────────────────────────────────────────────────────────┘

Table G2: Final Call Summary (Post-Call, Written Once)
┌────────────────────────────────────────────────────────────────┐
│ call_id | call_timestamp | call_duration | call_status |      │
│ call_type_final | primary_risk_detected | max_risk_score |    │
│ call_summary | key_moments | dominant_concern | resolution |  │
│ dispatcher_id | dispatcher_stress_level_avg |                 │
│ dispatcher_empathy_score | caller_stress_reduction |          │
│ audio_quality_score_final | transcript_available |            │
│ improvement_area_1 | improvement_area_2 | coaching_suggestion │
│                                                                │
│ 'c_2025010115030001' | '2025-01-01T15:03:00Z' | 179.5 |       │
│ 'completed' | 'mental_health' | 'suicide' | 72.3 |            │
│ 'Suicidal ideation call. Caller expressed hopelessness.' |    │
│ [{'ts': 30s, 'event': 'Risk spike', 'desc': '...'},          │
│  {'ts': 120s, 'event': 'Caller calmed', 'desc': '...'}] |     │
│ 'Suicidal ideation' | 'Dispatch mental health team' |         │
│ 'dispatcher_287' | 35.2 | 89.0 | 18.5% |                     │
│ 92.0 | true | 'Improve caller documentation' |               │
│ 'Better follow-up procedures' | 'Great empathy shown' | ...   │
│                                                                │
│ Storage: Partitioned Delta table                              │
│ Partitioning: call_timestamp (YYYY/MM/DD)                     │
│ Update: Written once, immutable after (ACID delete for rewrite)│
│ Retention: 3 years (analysis + regulatory)                    │
│ Access: QA system, training platform, analytics               │
│ Size: ~2KB per call × 100M calls/year = 200GB/year            │
└────────────────────────────────────────────────────────────────┘

Table G3: PSAP Daily Aggregate Reports
┌────────────────────────────────────────────────────────────────┐
│ reporting_date | psap_id | psap_region | calls_processed_today │
│ total_call_duration_hours | average_call_duration | ...        │
│ high_risk_calls_detected | suicide_risk_calls |                │
│ medical_emergency_calls | dispatcher_avg_empathy |             │
│ de_escalation_success_rate | protocol_adherence_rate |         │
│ busiest_time_of_day | most_common_call_type |                 │
│ psap_rank_by_risk_detection | psap_rank_by_empathy |           │
│ model_accuracy_in_this_psap | false_positive_rate |            │
│ improvement_recommendations | ...                              │
│                                                                │
│ '2025-01-01' | 'psap_0042' | 'Denver, CO' | 1,247 |           │
│ 62.3 | 3m 0s | 89.0 | 78 | 34 | 56 | 34 | 87.5 |             │
│ 0.92 | 0.88 | '14:00-14:59' | 'mental_health' | 142 |         │
│ 287 | 0.91 | 0.08 | 'Improve de-escalation protocols' | ... │
│                                                                │
│ Storage: Partitioned Delta table                              │
│ Partitioning: reporting_date (YYYY/MM/DD)                     │
│ Update: Daily at 6:00 AM (after batch inference)              │
│ Access: PSAP director dashboards, state oversight, analytics  │
│ Retention: 5 years (trend analysis)                           │
│ Size: 2,000 PSAPs × 365 days = 730K rows/year = ~3GB/year     │
└────────────────────────────────────────────────────────────────┘

All GOLD tables are Delta-format with:
✓ Schema enforcement (prevents corruption)
✓ Version control (can time-travel to past states)
✓ ACID transactions (consistency guaranteed)
✓ Encryption at rest (PII protection)
✓ Row-level security (PSAP data isolation)
✓ Audit logging (all access tracked)
```

---

## LAYER 6: FEEDBACK LOOP & CONTINUOUS IMPROVEMENT

```
┌────────────────────────────────────────────────────────────────────┐
│      LAYER 6: FEEDBACK & CONTINUOUS IMPROVEMENT MECHANISMS          │
│              Data-Driven Model Refinement Cycle                     │
└────────────────────────────────────────────────────────────────────┘

FB1: Real-Time Dispatcher Feedback
┌────────────────────────────────────────────────────────────────┐
│ UI Component on Agent Dashboard:                              │
│ "Was the AI recommendation helpful?"                          │
│   [👍 Helpful] [👎 Not Helpful] [😐 Neutral]                 │
│                                                                │
│ Captured when:                                                 │
│ • During call: For each recommendation shown                   │
│ • Post-call: "AI flagged as suicide risk - correct?" [Y/N]   │
│                                                                │
│ Storage: FB1 table in Gold layer                              │
│                                                                │
│ Metrics collected:                                             │
│ • Dispatcher assessment (helpful/unhelpful/neutral)            │
│ • AI recommendation that was provided                          │
│ • Free-text comment (optional)                                │
│ • Outcome (if immediately known)                              │
│                                                                │
│ Weekly summary:                                                │
│ • % of recommendations rated helpful (target: >85%)            │
│ • False positive rate (unnecessary alerts)                     │
│ • False negative rate (missed risks)                           │
│ • Feedback sentiment (are dispatchers satisfied?)              │
│                                                                │
│ Action: If helpful % drops below 80%, trigger investigation   │
│ ("What's wrong with the model?")                              │
└────────────────────────────────────────────────────────────────┘

FB2: Outcome Validation (Automated)
┌────────────────────────────────────────────────────────────────┐
│ Daily job: Match 911 calls to dispatch outcomes                │
│                                                                │
│ Data sources:                                                  │
│ • EMS dispatch records: Who was sent, when arrived             │
│ • Hospital admission records: ED visit, admitted, diagnosis   │
│ • Police records: Arrest status, incident type                │
│ • Follow-up wellness checks: Mental health interventions      │
│ • 48-hour outcome: Was the emergency real? Severity?          │
│                                                                │
│ Linking logic:                                                 │
│ IF call_type_predicted = 'medical' AND                        │
│    ambulance_dispatched = TRUE AND                            │
│    hospital_admitted = TRUE                                    │
│ THEN prediction_accuracy = TRUE (model was right)             │
│                                                                │
│ IF call_type_predicted = 'medical' AND                        │
│    no_ambulance_dispatched AND                                │
│    patient_released_at_scene                                  │
│ THEN prediction_accuracy = FALSE (overestimated severity)      │
│                                                                │
│ Storage: FB2 table                                             │
│                                                                │
│ Metrics:                                                       │
│ • True Positive Rate: (correct predictions) / (all correct)    │
│ • False Positive Rate: (wrong alerts) / (non-emergency)        │
│ • False Negative Rate: (missed risks) / (actual emergencies)   │
│ • Precision: (correct alerts) / (all alerts)                   │
│ • Recall: (caught risks) / (all risks)                         │
│                                                                │
│ Alerting:                                                      │
│ IF false_negative_rate > 5% THEN emergency retrain triggered   │
│ IF false_positive_rate > 20% THEN adjust threshold             │
│ Monthly review: How are models performing in the real world?   │
└────────────────────────────────────────────────────────────────┘

FB3: Active Learning & Smart Labeling
┌────────────────────────────────────────────────────────────────┐
│ Identify high-uncertainty predictions for priority human       │
│ review (to improve training data quality)                      │
│                                                                │
│ Process:                                                       │
│ 1. Run weekly inference on all calls                           │
│ 2. Identify low-confidence predictions:                        │
│    • confidence_score < 0.60 (unsure)                          │
│    • conflicting_signals_detected = TRUE (models disagree)    │
│    • near_decision_boundary = TRUE (e.g., 0.51 risk)          │
│ 3. Extract top 100 uncertain calls                             │
│ 4. Flag for human labeling (priority queue)                    │
│ 5. Dispatcher + QA team labels in 48 hours                     │
│ 6. Merge into training data for next weekly retrain            │
│                                                                │
│ Benefit: Models learn on edge cases they struggle with         │
│                                                                │
│ Query example:                                                 │
│ SELECT call_id, ai_prediction, confidence, actual_outcome     │
│ FROM predictions                                               │
│ WHERE confidence < 0.60 OR conflicting_signals = TRUE          │
│ ORDER BY confidence ASC LIMIT 100                              │
└────────────────────────────────────────────────────────────────┘

FB4: Labeling Pipeline (Training Data Generation)
┌────────────────────────────────────────────────────────────────┐
│ How do we get labels for training?                             │
│                                                                │
│ Source 1: Expert Human Raters (PRIMARY)                        │
│ • Sample 500 random calls/week                                 │
│ • 10 trained SMEs listen + rate (via web UI)                  │
│ • Rate: call_type, suicide risk, stress level                 │
│ • Inter-rater agreement: Kappa > 0.75 threshold               │
│ • Cost: 10 raters × 2 hrs/week × 50 weeks × $50/hr = $50K/yr │
│ • Coverage: 26K labels/year (sufficient for weekly retrain)   │
│ • Latency: 2 weeks from call to label                         │
│ • Quality: High (expert consensus)                            │
│                                                                │
│ Source 2: PSAP Post-Call Feedback (WEAK LABELS)               │
│ • After dispatch, ask dispatcher: "What was this call?"       │
│ • Auto-populated options: suicide, medical, police, etc.      │
│ • Coverage: ~50% of calls (not all dispatchers respond)       │
│ • Quality: Medium (dispatcher memory, bias)                    │
│ • Cost: Free (built into CRM system)                          │
│ • Usage: Supplement training, monthly retraining             │
│                                                                │
│ Source 3: Outcome Data (OBJECTIVE GROUND TRUTH)               │
│ • Link to dispatch outcomes 24-48 hours later                 │
│ • If ambulance sent and patient hospitalized → medical case   │
│ • If arrest made → police case                                │
│ • Automatically labeled (no human effort)                      │
│ • Cost: Free (data already exists)                            │
│ • Coverage: 70-80% of calls (outcomes available)              │
│ • Quality: High (objective, but may miss prevented outcomes)   │
│ • Usage: Quarterly validation, long-term model calibration    │
│                                                                │
│ Source 4: Active Learning (see FB3 above)                      │
│ • 100 high-uncertainty calls/week flagged for expert review   │
│ • Quick-label (5 min per call) to improve edge cases          │
│ • Cost: ~8 hours/week = $400/week = $20K/year                │
│ • Usage: Weekly retraining, improve on hard cases             │
│                                                                │
│ Label Consensus & Quality Control:                             │
│ • Compute inter-rater agreement (Kappa)                       │
│ • Only keep labels with Kappa > 0.75                          │
│ • For disagreements, use majority vote                         │
│ • Monthly audit: Sample 50 labeled calls, verify accuracy      │
│                                                                │
│ Storage: Labels table (matched to call_id)                     │
│ Lifecycle: Keep indefinitely (training data is precious)       │
└────────────────────────────────────────────────────────────────┘

Weekly Improvement Cycle
┌────────────────────────────────────────────────────────────────┐
│ Sunday 2 AM:  Start training job                              │
│   ├─ Pull features (F1, F2) for last 3 months                 │
│   ├─ Pull labels from all 4 sources                           │
│   ├─ Merge, deduplicate, quality-check                        │
│   ├─ Train 8 models in parallel                               │
│   ├─ Validate on hold-out test set                            │
│   ├─ Compare to champion model                                │
│   └─ If better: promote to Staging (5% of calls)              │
│                                                                │
│ Monday 9 AM:  Review results                                  │
│   └─ Data scientist reviews metrics, decides on promotion     │
│                                                                │
│ Tuesday AM:   A/B test (if promoted to Staging)               │
│   ├─ 5% of calls → New model (Staging)                        │
│   ├─ 95% of calls → Champion model (Production)               │
│   └─ Compare dispatcher feedback metrics                      │
│                                                                │
│ Friday 4 PM:  Analyze A/B test results                        │
│   ├─ If new model better → Promote Staging → Production      │
│   ├─ If new model worse → Keep champion, archive new          │
│   └─ Update MLflow with decision                              │
│                                                                │
│ Daily (all week): Monitor production metrics                  │
│   ├─ Inference latency (<100ms target)                        │
│   ├─ Model confidence (>0.75 target)                          │
│   ├─ Prediction distribution (anomalies?)                     │
│   ├─ Dispatcher feedback (>85% helpful target)                │
│   ├─ False positive / negative rates                          │
│   └─ Alert if any metric out of threshold                     │
│                                                                │
│ Continuous: Collect feedback                                  │
│   ├─ Real-time feedback from dispatcher UI (FB1)              │
│   ├─ Outcome validation from dispatch systems (FB2)           │
│   ├─ Active learning queue of uncertain calls (FB3)           │
│   └─ All feeds into labeling pool for next week's train       │
└────────────────────────────────────────────────────────────────┘
```

---

## COMPLETE DATA FLOW VISUALIZATION

```
                          ┌─────────────────────────────────────┐
                          │  DUAL-TRACK VOICE ANALYTICS SYSTEM  │
                          │     Databricks Architecture         │
                          └─────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════════

TRACK A: BATCH (Historical Processing - Daily)

                    S3 Landing Zone
                    (WAV Files)
                          │
                          │ Auto Loader
                          ▼
                    ┌──────────────┐
                    │ BRONZE LAYER │ (Immutable, 7-yr retention)
                    │ • Raw audio  │
                    │ • Metadata   │
                    │ • Quality    │
                    └──────────────┘
                          │
         ┌────────────────┼────────────────┐
         │                │                │
         ▼                ▼                ▼
    ┌────────┐    ┌────────────┐    ┌──────────┐
    │ Acoustic│    │ Diarization│    │Transcription
    │Features │    │(speaker)   │    │(selective)
    │Extraction   │            │    │
    │(GPU 50h) │   │(GPU 20h)   │    │(API)
    └────────┘    └────────────┘    └──────────┘
         │              │                │
         ▼              ▼                ▼
    ┌────────────────────────────────────────┐
    │        SILVER LAYER (Features)         │
    │ S1: Acoustic (1,800 frames/call)       │
    │ S2: Diarization                        │
    │ S3: Speaker characteristics            │
    │ S4: Selective transcripts              │
    │ S5: De-identification audit            │
    │ (50GB/day, 1.5TB/month)                │
    └────────────────────────────────────────┘
              │
              │ Aggregation (Spark SQL)
              ▼
    ┌────────────────────────────────────────┐
    │   FEATURE ENGINEERING (Layer 3)         │
    │ F1: Call-level aggregates (1 row/call) │
    │     74 features: duration, pitch,      │
    │     energy, stress, urgency, etc.      │
    │ F2: Risk score features                │
    │     Emotional/behavioral composites    │
    └────────────────────────────────────────┘
              │
              │ Weekly training
              ▼
    ┌────────────────────────────────────────┐
    │  ML MODEL TRAINING (Layer 4)            │
    │ Every Sunday 2 AM                       │
    │ • M3.1: Call Type Classifier           │
    │ • M3.2: Suicide Risk                   │
    │ • M3.3: Medical Emergency              │
    │ • M3.4: Violence Risk                  │
    │ • M3.5: Mental Health Crisis           │
    │ • M3.6: Stress Level                   │
    │ • M3.7: Dispatcher Empathy             │
    │ • M3.8: Repeat Caller Escalation       │
    │ (MLflow Model Registry)                │
    └────────────────────────────────────────┘
              │
              │ Batch inference (Daily 5 AM)
              │ All 2M calls scored
              ▼
    ┌────────────────────────────────────────┐
    │      GOLD LAYER (Ready for Use)        │
    │ G2: Call Summary (final analysis)      │
    │ G3: PSAP Aggregate Reports             │
    │ (Agent dashboards, QA systems)         │
    └────────────────────────────────────────┘
              │
              │ Feedback loop
              │ (outcome validation, labeling)
              └──→ (Back to training data)

═══════════════════════════════════════════════════════════════════════════════

TRACK B: REAL-TIME (Live Call Processing)

         2,000 PSAP Audio Streams
         (During active calls)
              │
              │ Kafka Topic: 911_calls_stream
              │ (20ms frames, 100K frames/sec peak)
              ▼
    ┌────────────────────────────────┐
    │ STREAMING FEATURE EXTRACTION   │
    │ (Real-time, CPU-efficient)     │
    │ • 100ms sliding windows        │
    │ • 20 key features extracted    │
    │ • <5ms per window              │
    │ (2 compute clusters, 80 cores) │
    └────────────────────────────────┘
              │
              │ Features accumulated every 500ms
              ▼
    ┌────────────────────────────────┐
    │  REAL-TIME MODEL SERVING       │
    │ (Layer 4)                      │
    │                                │
    │ Feature Vector (74 values)     │
    │       │                         │
    │       ├─→ 8 models in parallel  │
    │       │   (<50ms total)         │
    │       └─→ Ensemble aggregation  │
    │                                │
    │ Output: Risk scores + actions  │
    │ Confidence: 0-1                │
    │                                │
    │ Deployment:                    │
    │ • Databricks Model Serving     │
    │ • 10 replicas × 1 T4 GPU       │
    │ • Auto-scale (5-50)            │
    │ • Sub-100ms latency SLA        │
    └────────────────────────────────┘
              │
              │ Update every 500ms
              ▼
    ┌────────────────────────────────┐
    │  GOLD LAYER - REAL-TIME TABLE  │
    │ (Layer 5)                      │
    │ G1: Current Call State         │
    │ • Current risk scores          │
    │ • Risk trend (increasing/dec)  │
    │ • Recommendations              │
    │ • De-escalation tips           │
    │ (Delta Live Table)             │
    └────────────────────────────────┘
              │
              │ WebSocket streaming
              ▼
    ┌────────────────────────────────┐
    │ DISPATCHER TERMINALS           │
    │ (Agent Dashboard)              │
    │                                │
    │ ┌────────────────────────────┐│
    │ │ CALL: c_2025010115030001  ││
    │ │ RISK: 🔴 CRITICAL (72.3)  ││
    │ │ TYPE: Suicide Ideation     ││
    │ │ ⚠️  RECOMMENDATION:         ││
    │ │ Activate crisis protocol.  ││
    │ │ Use calm tone. Ask about   ││
    │ │ support systems.           ││
    │ │ Confidence: 81%            ││
    │ │                            ││
    │ │ [👍 Helpful] [👎 Not Help] ││
    │ │ [Submit Feedback]          ││
    │ └────────────────────────────┘│
    └────────────────────────────────┘
              │
              │ Dispatcher feedback (real-time)
              │ (helpful / not helpful / neutral)
              ▼
    ┌────────────────────────────────┐
    │  FEEDBACK LAYER (Layer 6)      │
    │                                │
    │ FB1: Real-time feedback        │
    │ FB2: Outcome validation        │
    │ FB3: Active learning queue     │
    │ FB4: Labeling pipeline         │
    │                                │
    │ (Feeds back into training)     │
    └────────────────────────────────┘
              │
              └──→ Weekly retraining cycle

═══════════════════════════════════════════════════════════════════════════════

MONITORING & OBSERVABILITY (Continuous)

    ┌─────────────────────────────────────────────────────────┐
    │ Databricks Monitoring Dashboard                         │
    │                                                         │
    │ • Inference Latency: 95ms avg (target: <100ms)         │
    │ • Model Confidence: 0.81 avg (target: >0.75)           │
    │ • Prediction Distribution: Stable (no drift detected)   │
    │ • Data Quality Score: 92% (target: >90%)               │
    │ • Dispatcher Feedback: 87% helpful (target: >85%)       │
    │ • False Positive Rate: 8% (target: <10%)               │
    │ • False Negative Rate: 3% (target: <5%)                │
    │ • Alert: Feature drift detected in stress_level → Redo │
    │                                                         │
    │ Automatic alerting:                                     │
    │ • Latency spike → Page on-call engineer                │
    │ • Confidence drop → Trigger retraining                 │
    │ • False negative spike → Manual review required        │
    │ • Data quality drop → Pause model serving, fallback    │
    └─────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════════

COMPLIANCE & GOVERNANCE (Constant)

    ┌─────────────────────────────────────────────────────────┐
    │ Unity Catalog Access Control                            │
    │                                                         │
    │ • Bronze: Engineers only (raw PII audio)                │
    │ • Silver: Data scientists only (training data)          │
    │ • Gold: QA team + dispatchers + analysts                │
    │ • Models: MLflow-registered, version controlled         │
    │ • Audit trail: All access logged, timestamped           │
    │                                                         │
    │ De-identification Verification:                         │
    │ • 1% spot-check of masked transcripts (quality)        │
    │ • One-way hashing (can't reverse-engineer PII)          │
    │ • Authorized re-identification (court orders, LE)       │
    │ • Compliance: HIPAA, state privacy laws, GDPR           │
    │                                                         │
    │ Model Governance:                                       │
    │ • MLflow: Version control, metadata, lineage            │
    │ • Model Registry: Dev → Staging → Prod workflow        │
    │ • Approval: Manual sign-off before production           │
    │ • Rollback: Automatic if metrics degrade 5%             │
    │ • Explainability: SHAP values for high-risk decisions   │
    └─────────────────────────────────────────────────────────┘
```

---

## TECHNICAL SPECIFICATIONS SUMMARY

```
┌──────────────────────────────────────────────────────────────────┐
│                    SYSTEM SPECIFICATIONS                         │
└──────────────────────────────────────────────────────────────────┘

COMPUTE INFRASTRUCTURE:
├─ Batch GPU Cluster (Batch processing)
│  ├─ 50 × NVIDIA A100 GPUs (80GB memory each)
│  ├─ 400 × CPU cores (16-core per node)
│  ├─ 2TB total RAM
│  └─ Cost: $150K/month (reserved instances)
│
├─ Real-Time Streaming Cluster (24/7 live processing)
│  ├─ 2 × 10-node clusters (80 cores each)
│  ├─ No GPUs (feature extraction is CPU-efficient)
│  ├─ 256GB RAM total
│  └─ Cost: $60K/month
│
└─ Model Serving Cluster (Inference)
   ├─ 10-50 auto-scaling replicas
   ├─ 1 × T4 GPU per replica
   ├─ T4 cheaper than A100, sufficient for inference
   └─ Cost: $30K/month (24/7)

TOTAL COMPUTE: ~$240K/month (~$3M/year)

STORAGE:
├─ Bronze (Raw audio): 300TB/year
│  ├─ Compression: Gzip (3:1 ratio)
│  ├─ Cost: $10/TB/month = $3K/month
│  └─ Total: $36K/year
│
├─ Silver (Features): 18TB/year
│  ├─ Compression: Snappy (2:1)
│  ├─ Cost: $10/TB/month = $150/month
│  └─ Total: $1.8K/year
│
├─ Gold (Aggregated): 5TB/year
│  ├─ Compression: Snappy (2:1)
│  ├─ Cost: $10/TB/month = $50/month
│  └─ Total: $600/year
│
└─ Databricks Workspace: $20K/month

TOTAL STORAGE: ~$250K/year

DATA PROCESSING:
├─ Batch feature extraction: ~$1.2M/year (GPU hours)
├─ Weekly model training: $1.5K/year (minimal)
├─ Daily batch inference: $2.5K/year (minimal)
├─ Real-time streaming: $60K/month = $720K/year
├─ Transcription (selective): $1.8M/year (30M calls × $0.02/min)
└─ Human labeling: $70K/year (500 calls/week × 10 raters)

TOTAL PROCESSING: ~$4.6M/year

INFRASTRUCTURE SUMMARY:
├─ Cloud: Azure (Databricks runs on Azure, AWS, or GCP)
├─ Data warehousing: Databricks Delta Lake (on cloud storage)
├─ ML framework: MLflow + scikit-learn/XGBoost/PyTorch
├─ Stream processing: Kafka + Spark Structured Streaming
├─ Monitoring: Databricks monitoring + custom alerts
└─ Access control: Unity Catalog + row-level security

ANNUAL COST ESTIMATE:
├─ Compute: $3.0M
├─ Storage: $0.25M
├─ Processing: $4.6M
├─ Labor (5 FTE data scientists): $0.75M
├─ Infrastructure/support: $0.5M
└─ TOTAL: ~$9.1M/year

ROI Justification:
• 100M calls/year × $0.05 value/call avoided error = $5M value
• Avoided liability from missed suicides/medical emergencies
• Improved dispatcher efficiency (fewer false alerts)
• Payback period: ~1.5-2 years
```

---

## DEPLOYMENT ROADMAP

```
Phase 1: MVP (Months 1-3)
├─ Set up Databricks workspace
├─ Implement bronze layer (data ingestion)
├─ Build batch feature extraction (S1-S3)
├─ Train one model (call type classifier - easiest)
├─ Pilot with 1 PSAP (Colorado)
└─ Success metrics: 87% accuracy on call classification

Phase 2: Expand Models (Months 4-6)
├─ Train remaining 7 models (suicide, medical, etc.)
├─ Implement selective transcription
├─ Deploy to 5 more PSAPs
├─ Refine feedback loop
└─ Success metrics: All models in production, >80% dispatcher satisfaction

Phase 3: Real-Time (Months 7-9)
├─ Stand up real-time streaming infrastructure
├─ Deploy model serving endpoints
├─ Build dispatcher dashboard
├─ A/B test real-time vs batch recommendations
└─ Success metrics: <100ms latency, live system stable

Phase 4: Scale (Months 10-18)
├─ Gradual rollout to all 2,000 PSAPs
├─ Regional customization (if needed)
├─ Advanced features (multimodal models, etc.)
├─ Continuous improvement loop
└─ Success metrics: System adopted across all PSAPs, measurable impact

Total Timeline: 12-18 months to full production
```

---

This comprehensive document covers:
✓ 74+ audio features extracted
✓ 80+ use cases and outputs
✓ Complete dual-track architecture (batch + real-time)
✓ 8 ML models detailed
✓ Feature engineering with 74 aggregated features per call
✓ Real-time serving (<100ms latency)
✓ Feedback loops and continuous improvement
✓ Cost analysis and ROI
✓ Deployment roadmap
✓ Compliance and governance
✓ Complete data flow diagrams
✓ Technical specifications



<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>


Perfect! I've created a comprehensive document listing **all 142 non-ML features** you can extract from WAV files without any machine learning.

## Quick Summary:

### **142 Non-ML Features (67% of total 212 features)**

#### **Category 1: Acoustic/Signal Features (103 features)**
1. **F0/Pitch (4)** - Mean, std, min, max pitch
2. **MFCC (39)** - 13 coefficients × 3 statistics
3. **Spectral (12)** - Centroid, rolloff, flux, contrast, flatness, bandwidth
4. **Temporal/Energy (20)** - Zero-crossing, RMS, silence ratio, pauses, SNR
5. **Mel-Spectrogram (18)** - 8 mel bands × 2 statistics + 2 extra
6. **Delta Features (10)** - Rate of change in MFCCs, ZCR, F0

#### **Category 2: Paralinguistic Features (20 features)**
1. **Voice Quality (8)** - Jitter, shimmer, HNR, NHR
2. **Prosody (12)** - Pitch range, intensity, speaking rate, pauses

#### **Category 3: Contextual Features (19 features)**
1. **Background Noise (6)** - Siren, music, TV, traffic, indoor, echo detection
2. **Environment (2)** - Crowded, silence ratio
3. **Temporal (4)** - Hour, night, weekend, holiday
4. **Geographic (3)** - Urban, crime rate, population density
5. **Call Metadata (4)** - Duration, quality, dispatcher experience

# list everything that you want me to extract out of the wav files, that does not require machine learning!

Write a detailed md for each of the features/detections.
also the detailed schema like the following:

sample_rate
psap_location
bit_rate
channels
audio_bytes_base64
mfcc_mean
mfcc_std
spectral_centroid_mean
spectral_centroid_std
spectral_rolloff_mean
bandwidth
flux
flatness
zero_crossing_rate_mean
tempo
onset_count
rms_mean
rms_std
silence_duration_ratio
pitch_mean
pitch_std
pitch_vibrato_freq
energy_mean
energy_std
voice_activity_ratio
speech rate
jitter
shimmer
nhr
hnr
keywords
pitch_contour_trajectory
energy_contour_trajectory
speech_rate_wpm
pause_frequency
pause_duration_mean
voice_quality_roughness
voice_quality_breathiness
voice_quality_strain
fundamental_frequency
formant_frequencies
vibrato_frequency
vibrato_depth
speaking_duration
listening_duration
interruption_count
overlap_duration
speech_rhythm_regularity
background_sound_id
speaker_id
speaker_segment_start_time
speaker_segment_end_time
speaker_segment_duration
speaker_identification_confidence
speaker_type
voice_strain
pitch_std as pitch_instability
energy_volatility
speech_regularity_score
stress_indicator_score
deception_likelihood
emotion_label
HIGH_FRUSTRATION' as alert_type
'ATTENTION_RECOMMENDED' as recommend_action
CARDIAC_ARREST as alert_type
'CPR_RECOMMENDED' as recommed_action
Drone dispatch' as alert_type
Noise complaint
Parking violation
Report filing
Routing

Below is a **clean, implementable feature specification** restricted to things you can compute from a WAV file (plus simple metadata) **without any machine learning**.

For each feature I give:

- **What it is**
- **Why it matters for 911**
- **How to compute (non‑ML)**
- **Schema name + type**

I also clearly mark where something in your list **requires ML** so you can exclude or defer it.

***

# 1. Core Audio \& Call Metadata

These come from the WAV header and your PSAP/CTI system, no ML.

### 1.1 `sample_rate` (int)

- **What:** Number of samples per second (Hz), e.g., 8000 or 16000.
- **Why:** Needed to interpret all time/frequency features; 8 kHz is typical for telephony.
- **How:** From WAV file header (e.g., Python `wave` or `soundfile`).
- **Schema:**
    - `sample_rate` – `INT` (e.g., 8000)

***

### 1.2 `bit_rate` (int)

- **What:** Bits per second (codec dependent). For PCM: `sample_rate * bits_per_sample * channels`.
- **Why:** Confirms audio encoding quality; low bit rate may degrade features.
- **How:** From WAV header (`sampwidth` in bytes × 8 × sample_rate × channels).
- **Schema:**
    - `bit_rate` – `INT` (bits/second)

***

### 1.3 `channels` (int)

- **What:** Number of audio channels (1=mono, 2=stereo).
- **Why:** 911 audio is usually mono; if not, you may need down-mixing.
- **How:** From WAV header (`getnchannels()`).
- **Schema:**
    - `channels` – `INT`

***

### 1.4 `audio_bytes_base64` (string)

- **What:** Base64-encoded raw PCM or WAV bytes.
- **Why:** For storage/transport of the raw audio in JSON or DB rows.
- **How:** Read file bytes, base64 encode.
- **Schema:**
    - `audio_bytes_base64` – `STRING`

***

### 1.5 `psap_location` (string)

- **What:** Identifier of the PSAP or call center (e.g., “DENVER_PSAP_1”).
- **Why:** Needed to group performance and drift by site.
- **How:** From CTI/metadata; no audio processing.
- **Schema:**
    - `psap_location` – `STRING`

***

### 1.6 `speaking_duration` / `listening_duration` (float)

- **What:** Approximated time segments when **caller speaks** vs **silence/other**.
- **Why:** Dispatcher workflow analysis; ratio of speaking vs listening.
- **How (non‑ML approximation):**
    - Voice activity approximation from RMS energy threshold.
    - Mark frames as “speech” if RMS above threshold; sum durations.
- **Schema:**
    - `speaking_duration` – `FLOAT` (seconds)
    - `listening_duration` – `FLOAT` (seconds)

> **Note:** A more accurate VAD would use ML, but you can approximate with RMS + thresholds.

***

# 2. Spectral \& Energy Features

All of these are **standard DSP**, no ML.

Assume:

- Audio $y$ (float32 mono), sample rate $sr$.
- Use `librosa` or equivalent.

***

### 2.1 `mfcc_mean`, `mfcc_std` (arrays or reduced stats)

- **What:** Statistics over Mel-Frequency Cepstral Coefficients.
- **Why:** Encodes timbre; helps differentiate breathing types, background sounds.
- **How:**
    - `mfcc = librosa.feature.mfcc(y, sr, n_mfcc=13)`
    - For each coefficient: mean \& std.
- **Schema options:**
    - If you want aggregated:
        - `mfcc_mean` – `ARRAY<FLOAT>` (length 13)
        - `mfcc_std` – `ARRAY<FLOAT>` (length 13)
    - OR flattened columns:
        - `mfcc_1_mean` … `mfcc_13_mean` – `FLOAT`
        - `mfcc_1_std` … `mfcc_13_std` – `FLOAT`

***

### 2.2 `spectral_centroid_mean`, `spectral_centroid_std`

- **What:** Center of mass of spectrum.
- **Why:** High centroid → bright/harsh sounds; low → dull/low‑freq (like breathing).
- **How:**
    - `cent = librosa.feature.spectral_centroid(y, sr)`
    - Mean \& std over time.
- **Schema:**
    - `spectral_centroid_mean` – `FLOAT` (Hz)
    - `spectral_centroid_std` – `FLOAT`

***

### 2.3 `spectral_rolloff_mean`

- **What:** Frequency below which 85% of spectral energy lies.
- **Why:** Indicates how high the dominant energy goes; gunshots vs speech vs breathing.
- **How:**
    - `roll = librosa.feature.spectral_rolloff(y, sr, roll_percent=0.85)`
    - Mean is enough.
- **Schema:**
    - `spectral_rolloff_mean` – `FLOAT` (Hz)

***

### 2.4 `bandwidth`

- **What:** Spectral bandwidth (spread of frequencies).
- **Why:** Noisy vs tonal signals.
- **How:**
    - `bw = librosa.feature.spectral_bandwidth(y, sr)`
    - Use mean.
- **Schema:**
    - `bandwidth` – `FLOAT` (Hz)

***

### 2.5 `flux`

- **What:** Spectral flux = frame‑to‑frame change in magnitude spectrum.
- **Why:** Measures how “busy” or abrupt the audio is (gunshots, sudden gasps).
- **How:**
    - Compute STFT; sum abs differences between frames; take mean.
- **Schema:**
    - `flux` – `FLOAT`

***

### 2.6 `flatness`

- **What:** Spectral flatness (how noise‑like vs tone‑like).
- **Why:** Flat = noise (traffic, TV); peaky = speech/tones.
- **How:**
    - `flat = librosa.feature.spectral_flatness(y)`; mean.
- **Schema:**
    - `flatness` – `FLOAT` (0–1)

***

### 2.7 `zero_crossing_rate_mean`

- **What:** Proportion of sign changes per frame.
- **Why:** High for noisy \& fricative sounds.
- **How:**
    - `zcr = librosa.feature.zero_crossing_rate(y)`; mean.
- **Schema:**
    - `zero_crossing_rate_mean` – `FLOAT` (0–1)

***

### 2.8 `rms_mean`, `rms_std`

- **What:** Root Mean Square energy over frames.
- **Why:** Loudness estimate and variability.
- **How:**
    - `rms = librosa.feature.rms(y)`; mean \& std.
- **Schema:**
    - `rms_mean` – `FLOAT`
    - `rms_std` – `FLOAT`

***

### 2.9 `silence_duration_ratio`

- **What:** Fraction of time the signal is effectively silent.
- **Why:** Agonal breathing often has long silent gaps; also indicates background noise level.
- **How:**
    - Convert amplitude to dB; ratio of frames below threshold (e.g., ‑40 dB).
- **Schema:**
    - `silence_duration_ratio` – `FLOAT` (0–1)

***

### 2.10 `energy_mean`, `energy_std`

- **What:** Mean and variance of short‑term energy.
- **Why:** Another view of loudness dynamic.
- **How:**
    - Use RMS or frame energy; compute mean \& std.
- **Schema:**
    - `energy_mean` – `FLOAT`
    - `energy_std` – `FLOAT`

***

### 2.11 `energy_volatility`

- **What:** How unstable energy is over time.
- **Why:** High volatility for gasping, crying, yelling.
- **How:**
    - Std of short‑term energy normalized by mean.
- **Schema:**
    - `energy_volatility` – `FLOAT`

***

### 2.12 `tempo`, `onset_count`  *(approximate, non‑ML)*

- **What:** Estimated tempo and count of onsets (transients).
- **Why:** Useful for structured sounds (music, sirens); less reliable for speech but can help detect rhythmic backgrounds.
- **How:**
    - `tempo, beats = librosa.beat.beat_track(y, sr)`
    - `onset_env = librosa.onset.onset_strength(y, sr)` then `librosa.onset.onset_detect`.
- **Schema:**
    - `tempo` – `FLOAT` (BPM, approximate)
    - `onset_count` – `INT`

***

# 3. Pitch \& Voice Quality Features

Still non‑ML; use pitch tracking and Praat/parselmouth.

***

### 3.1 `pitch_mean`, `pitch_std` (a.k.a. `fundamental_frequency` stats)

- **What:** Mean and std of fundamental frequency $f_0$.
- **Why:** Agonal breathing vs normal breathing vs speech; stress changes pitch.
- **How:**
    - Use librosa or Praat to get $f_0$ where voiced; compute mean \& std.
- **Schema:**
    - `fundamental_frequency_mean` / `pitch_mean` – `FLOAT` (Hz)
    - `fundamental_frequency_std` / `pitch_std` – `FLOAT` (Hz)

You can also alias:

- `pitch_instability` = `pitch_std`

***

### 3.2 `pitch_contour_trajectory`

- **What:** Time series of pitch over the call.
- **Why:** For downstream analysis or plotting.
- **How:**
    - Store decimated $f_0$ sequence (e.g., 10 Hz sampling).
- **Schema:**
    - `pitch_contour_trajectory` – `ARRAY<FLOAT>` (Hz; optional, can be big)

***

### 3.3 `vibrato_frequency`, `vibrato_depth`

- **What:** Rate \& depth of periodic pitch modulation.
- **Why:** Strong vibrato may indicate emotional stress or tremor (but be careful).
- **How (simple, non‑ML):**
    - Detrend pitch, run FFT on $f_0$ contour, look for a low‑frequency peak (e.g., 4–8 Hz) and its amplitude.
- **Schema:**
    - `vibrato_frequency` – `FLOAT` (Hz)
    - `vibrato_depth` – `FLOAT` (Hz amplitude)

***

### 3.4 `jitter`, `shimmer`, `hnr`, `nhr`

- **What:** Micro‑variability in pitch (jitter), amplitude (shimmer), and Harmonics‑to‑Noise / Noise‑to‑Harmonics ratios.
- **Why:** Agonal breathing and distressed speech are noisier and less periodic.
- **How:**
    - Use Praat via parselmouth; functions:
        - `Get jitter (local)`, `Get shimmer (local)`, `To Harmonicity (cc)` → HNR.
- **Schema:**
    - `jitter` – `FLOAT` (percentage or seconds)
    - `shimmer` – `FLOAT` (percentage)
    - `hnr` – `FLOAT` (dB)
    - `nhr` – `FLOAT` (ratio; can be derived from HNR)

***

### 3.5 `voice_quality_roughness`, `voice_quality_breathiness`, `voice_quality_strain`

These are **derived scalar scores from jitter/shimmer/HNR**, not ML:

- **What:**
    - Roughness: function of high jitter \& shimmer.
    - Breathiness: function of low HNR (high NHR).
    - Strain: function of high intensity + jitter/shimmer.
- **Why:** Give interpretable voice quality labels.
- **How (non‑ML heuristic):**
    - Example:
        - `roughness = normalize(jitter + shimmer)`
        - `breathiness = normalize(nhr)`
        - `strain = normalize(intensity_mean * (jitter + shimmer))`
- **Schema:**
    - `voice_quality_roughness` – `FLOAT` (0–1 heuristic)
    - `voice_quality_breathiness` – `FLOAT`
    - `voice_quality_strain` / `voice_strain` – `FLOAT`

> These are rule‑based scores; if you want them “intelligent”, that would become ML.

***

### 3.6 `formant_frequencies`

- **What:** Average of first few formants $F_1, F_2, F_3$.
- **Why:** Vocal tract configuration; may help with vowel quality or detecting non‑speech noise.
- **How:**
    - Use Praat LPC formant analysis; average formant tracks.
- **Schema:**
    - `formant_frequencies` – `ARRAY<FLOAT>` (Hz, e.g., [F1, F2, F3])

***

# 4. Timing, Rhythm, and Pauses

All can be done from energy thresholds; more precise would need ML VAD, but you can start non‑ML.

***

### 4.1 `voice_activity_ratio`

- **What:** Fraction of frames considered voice-active.
- **Why:** Rough measure of how “speech‑heavy” the audio is.
- **How:**
    - Use RMS/energy threshold to label frames as speech vs non‑speech; ratio of speech frames.
- **Schema:**
    - `voice_activity_ratio` – `FLOAT` (0–1)

***

### 4.2 `speech_rate_wpm` / `speech_rate` (words per minute)

- **What:** Approximate speech rate.
- **Why:** Panic and stress usually increase speaking rate (but also can reduce clarity).
- **How without ML:**
    - Use intensity peaks or syllable proxies:
        - Count intensity peaks as syllable approximations.
        - Estimate words as syllables / 1.3–1.5.
- **Schema:**
    - `speech_rate_wpm` – `FLOAT`
    - Alias: `speech_rate` – `FLOAT`

> True WPM needs transcripts → **ML ASR**. This is only an approximation.

***

### 4.3 `pause_frequency`, `pause_duration_mean`

- **What:** How often pauses occur and their average length.
- **Why:** Agonal breathing \& distress patterns show long, irregular pauses.
- **How:**
    - From RMS‑based speech/non‑speech segments; count pauses and their durations.
- **Schema:**
    - `pause_frequency` – `FLOAT` (pauses per second)
    - `pause_duration_mean` – `FLOAT` (seconds)

***

### 4.4 `speech_rhythm_regularity` / `speech_regularity_score`

- **What:** How regular the timing between syllable/energy peaks is.
- **Why:** Regular rhythm for normal speech; irregular for agonal, chaotic situations.
- **How (non‑ML):**
    - Extract inter‑peak intervals from energy contour; compute coefficient of variation (std/mean).
    - Convert to a “regularity score” $\approx 1 / (1 + cv)$.
- **Schema:**
    - `speech_rhythm_regularity` / `speech_regularity_score` – `FLOAT` (0–1 heuristic)

***

### 4.5 `interruption_count`, `overlap_duration`

These generally require **speaker diarization (ML)** to be precise.

- Non‑ML approximation:
    - If you have stereo with caller/dispatcher split, you can get overlaps.
    - For mono, you really need ML diarization.
- **Recommendation:**
    - Mark these as **future ML‑based**; not part of the strict non‑ML list.

***

# 5. Background \& Environment

All from spectral analysis and metadata; no ML.

***

### 5.1 `background_sound_id` *(non‑ML version as rule-based labels)*

- **What:** Coarse category of background environment based on spectral and noise features.
- **Why:** Noise type affects model reliability (party, sirens, traffic).
- **How (non‑ML heuristic):**
    - If siren band power high → `"SIREN"`
    - Else if music pattern (bass + treble) → `"MUSIC"`
    - Else if high flatness \& broadband noise → `"TRAFFIC_NOISE"`
    - Else `"QUIET"` / `"UNSPECIFIED"`.
- **Schema:**
    - `background_sound_id` – `STRING` (`"SIREN" | "MUSIC" | "TRAFFIC_NOISE" | "QUIET" | "UNSPECIFIED"`)

***

### 5.2 Noise/room flags (you can keep these as individual features too)

- Already covered:
    - `siren_detected` – `BOOLEAN`
    - `music_detected` – `BOOLEAN`
    - `traffic_detected` – `BOOLEAN`
    - `tv_radio_detected` – `BOOLEAN`
    - `indoor_detected` – `BOOLEAN`
    - `echo_detected` – `BOOLEAN`

These are great for debugging as well.

***

# 6. Speaker \& Identity Fields

Everything that touches **“who is speaking when”** or **speaker identity** is inherently ML unless you hard‑code metadata.

From your list:

- `speaker_id`
- `speaker_segment_start_time`
- `speaker_segment_end_time`
- `speaker_segment_duration`
- `speaker_identification_confidence`
- `speaker_type` (e.g., caller/dispatcher)

All of these **require ML diarization/speaker ID** if inferred from audio.

Non‑ML options:

- If your CTI already splits audio into **separate channels** (caller vs dispatcher), you can:
    - Set `speaker_type = "CALLER"` for one channel, `"DISPATCHER"` for the other.
    - Segment start/end/duration = whole file or segments defined by call metadata.
- But **you cannot infer speaker turns or identity from mono audio without ML**.

***

# 7. Stress / Emotion / Deception / Alert Types

These items in your list are **ML‑only** concepts:

- `stress_indicator_score`
- `deception_likelihood`
- `emotion_label`
- `HIGH_FRUSTRATION as alert_type`
- `'ATTENTION_RECOMMENDED' as recommend_action`
- `CARDIAC_ARREST as alert_type`
- `'CPR_RECOMMENDED' as recommend_action`
- `'Drone dispatch' as alert_type`
- `Noise complaint`, `Parking violation`, `Report filing`, `Routing`

Reason:

- They are **semantic** or **interpretive**; you cannot compute them with pure DSP.
- They need emotion/stress classifiers, semantic/NLP models, or business rules on top of ML outputs.

**Recommendation:**
Define schema fields for them (for future ML outputs), but **do not attempt to populate them from non‑ML extraction**.

Example schema for future:

- `emotion_label` – `STRING` (e.g., `"CALM" | "STRESSED" | "PANICKED"`)
- `stress_indicator_score` – `FLOAT` (0–1)
- `alert_type` – `STRING`
- `recommend_action` – `STRING`
- `deception_likelihood` – `FLOAT`

But mark them as **“requires ML”**.

***

# 8. Consolidated Non‑ML Feature Schema

Here is a **clean list you can implement now without ML**:

```text
sample_rate                           INT
bit_rate                              INT
channels                              INT
psap_location                         STRING
audio_bytes_base64                    STRING

# Spectral / MFCC / energy
mfcc_1_mean ... mfcc_13_mean          FLOAT
mfcc_1_std  ... mfcc_13_std           FLOAT
spectral_centroid_mean                FLOAT
spectral_centroid_std                 FLOAT
spectral_rolloff_mean                 FLOAT
bandwidth                             FLOAT
flux                                  FLOAT
flatness                              FLOAT
zero_crossing_rate_mean               FLOAT
rms_mean                              FLOAT
rms_std                               FLOAT
silence_duration_ratio                FLOAT
energy_mean                           FLOAT
energy_std                            FLOAT
energy_volatility                     FLOAT

# Tempo / onsets (approx)
tempo                                 FLOAT
onset_count                           INT

# Pitch / formants / vibrato
fundamental_frequency_mean            FLOAT
fundamental_frequency_std             FLOAT
pitch_instability                     FLOAT  (alias of std)
pitch_contour_trajectory              ARRAY<FLOAT>   (optional)
vibrato_frequency                     FLOAT
vibrato_depth                         FLOAT
formant_frequencies                   ARRAY<FLOAT>   (e.g., [F1,F2,F3])

# Voice activity & rate
voice_activity_ratio                  FLOAT
speaking_duration                     FLOAT
listening_duration                    FLOAT
speech_rate_wpm                       FLOAT
speech_rate                           FLOAT         (alias if desired)
pause_frequency                       FLOAT
pause_duration_mean                   FLOAT
speech_rhythm_regularity              FLOAT
speech_regularity_score               FLOAT

# Jitter / shimmer / HNR
jitter                                FLOAT
shimmer                               FLOAT
hnr                                   FLOAT
nhr                                   FLOAT

# Derived voice quality heuristics
voice_quality_roughness               FLOAT
voice_quality_breathiness             FLOAT
voice_quality_strain                  FLOAT
voice_strain                          FLOAT  (alias)

# Background / environment
background_sound_id                   STRING
siren_detected                        BOOLEAN
music_detected                        BOOLEAN
traffic_detected                      BOOLEAN
tv_radio_detected                     BOOLEAN
indoor_detected                       BOOLEAN
echo_detected                         BOOLEAN

# Optional contextual (from metadata, not ML)
call_duration_seconds                 FLOAT
audio_quality_rating                  STRING
dispatcher_experience_years           FLOAT
cti_system_version                    STRING
hour_of_day                           INT
is_night                              BOOLEAN
is_weekend                            BOOLEAN
is_holiday_period                     BOOLEAN
is_urban                              BOOLEAN
crime_rate                            FLOAT
population_density                    FLOAT
```

Everything **above** can be implemented **today** on your WAV files and metadata using only:

- `librosa`, `numpy`, `scipy`
- `praat-parselmouth`
- simple Python logic

Everything **not listed** from your big list (emotion, stress, deception, semantic alert types, true diarization) should be treated as **ML outputs you will add later**.

If you’d like, I can next:

- Turn this into a **formal feature spec MD file** with 1 section per feature, ready to drop into your repo.
- Or write **Databricks-ready PySpark code** that computes all of these at scale.
<span style="display:none">[^1][^2][^3]</span>

<div align="center">⁂</div>

[^1]: https://ppl-ai-file-upload.s3.amazonaws.com/web/direct-files/attachments/images/13971061/64e19cf6-7fd8-480f-ad9f-978fc47f5f8d/image.jpg

[^2]: https://ppl-ai-file-upload.s3.amazonaws.com/web/direct-files/attachments/images/13971061/5e3e3769-b7c0-4ce7-b09a-10f1a85782ba/Databricks-Centric_911_Voice_Analytics_Architecture__Complete_End-to-End_System_with_Feedback_Loops.jpg

[^3]: https://ppl-ai-file-upload.s3.amazonaws.com/web/direct-files/attachments/13971061/3fde8184-8979-4f0d-a9fd-f8eff435e61a/make_sample_conversation_wav.py

# Comprehensive 911 Voice Analytics on Databricks
## End-to-End Architecture for Real-Time Audio Analysis Without Transcription-First Dependency

---

## EXECUTIVE SUMMARY

This document provides a complete technical blueprint for building a production-grade voice analytics system for 911 emergency calls on Databricks. The architecture addresses the critical challenge: **Can we extract intelligence directly from audio without reliance on transcript-based approaches?**

**Key Finding**: While pure audio-based ML is theoretically possible, **hybrid architectures (audio features + transcripts) provide superior cost-effectiveness, maintainability, and real-time performance**. However, we address the customer's requirements by detailing both approaches.

---

## PART 1: COMPLETE FEATURE EXTRACTION BREAKDOWN

### 1.1 Audio Features Extracted from Raw WAV Files

#### **A. Acoustic Features (Real-Time & Batch)**

1. **Prosody Features**
   - Pitch (F0) - fundamental frequency variation
   - Intonation patterns (rising/falling)
   - Speech rate (words per minute)
   - Pause duration and frequency
   - Rhythm and tempo variations
   
   *Extraction*: PyAudio, librosa, Essentia libraries

2. **Spectral Features**
   - Mel-Frequency Cepstral Coefficients (MFCCs)
   - Chromagram (12-note musical scale)
   - Spectral centroid (brightness of sound)
   - Spectral roll-off
   - Zero-crossing rate
   
   *Extraction*: scipy.signal, librosa

3. **Energy Features**
   - RMS Energy (overall loudness)
   - Energy contour (energy over time)
   - Dynamic range
   - Energy distribution across frequency bands
   
   *Extraction*: scipy, numpy

4. **Temporal Features**
   - Onset detection (speech bursts)
   - Voiced/unvoiced segments
   - Voice activity detection (VAD)
   - Silence intervals
   
   *Extraction*: pyannote.audio, webrtcvad

#### **B. Voice Quality Metrics**

1. **Signal Quality**
   - Signal-to-Noise Ratio (SNR)
   - Noise floor estimation
   - Clipping detection
   - Background noise characterization
   
2. **Telephony-Specific**
   - Frequency response limitation (typical 300-3400 Hz)
   - Bandwidth restrictions
   - Codec artifacts detection
   - Echo presence detection
   
   *Extraction*: Custom DSP filters

#### **C. Emotional/Stress Indicators (No Transcription Required)**

1. **Stress Detection**
   - Pitch variance (higher variance = more stress)
   - Speech rate increase
   - Jitter in vocal fold vibration
   - Shimmer in amplitude
   - Formant frequency shift
   
2. **Emotional State Signals**
   - Voice tremor (wavering voice)
   - Breathiness (spectral characteristics)
   - Loudness variation
   - Creak/fry detection (breaking/cracking voice)
   
   *Pre-trained Models*: 
   - Emotion recognition models (e.g., wav2vec 2.0, HuBERT)
   - Stress detection models

#### **D. Speaker Characteristics**

1. **Speaker Diarization Features**
   - Speaker embeddings (x-vector, ECAPA-TDNN)
   - Speaker change detection
   - Number of speakers
   - Speaker duration
   - Turn-taking patterns
   
2. **Voice Biometrics**
   - Formant frequencies (F1, F2, F3, F4)
   - Voice activity segmentation
   - Speaker consistency
   
   *Pre-trained Models*:
   - pyannote.audio (speaker diarization)
   - speechbrain (speaker verification)

#### **E. Linguistic-Style Features (Without Transcription)**

1. **Speech Pattern Analysis**
   - Speaking speed variations
   - Pause patterns (hesitation, thinking)
   - Overlapping speech detection
   - Dominance detection (who speaks more)
   
2. **Vocalization Features**
   - Filler words detection (acoustic patterns of "uh", "um")
   - Laughter detection
   - Crying detection
   - Shouting/yelling detection
   - Whispering detection
   
   *Detection*: Custom CNN/RNN on spectrograms

#### **F. Emergency-Specific Audio Indicators**

1. **Hazard Detection**
   - Gunshot detection
   - Screaming/shouting detection
   - Breathing distress (gasping, shortness of breath)
   - Coughing patterns
   - Chest pain indicators (specific breathing patterns)
   - Seizure patterns (if audio captured)
   
2. **Environmental Audio**
   - Traffic noise detection
   - Siren/alarm detection
   - Breaking glass
   - Door slam/violent sounds
   - Water/drowning sounds
   
   *Detection*: Pre-trained event detection models

3. **Medical Indicators** (Audio patterns correlated with conditions)
   - Respiratory distress indicators
   - Cardiac-related breathing patterns
   - Stroke indicators (slurred speech patterns, not words)
   - Unconsciousness indicators
   
   *Detection*: Custom models trained on labeled emergency calls

---

### 1.2 Features from Speaker Diarization (No Text Needed)

For 911 calls with **mono recordings**:

```
For Each Call:
├─ Speaker 1 (Caller)
│  ├─ Total speaking time
│  ├─ Number of speech segments
│  ├─ Average segment duration
│  ├─ Pause frequency and duration
│  ├─ Speech rate (syllables/sec - estimated from audio)
│  ├─ Pitch statistics (min, max, mean, std)
│  ├─ Energy statistics
│  └─ Emotional state scores
│
├─ Speaker 2 (Dispatcher)
│  ├─ Same features as Speaker 1
│  └─ Response time after caller speech
│
└─ Interaction Features
   ├─ Turn-taking efficiency
   ├─ Overlap/interruption count
   ├─ Total conversation duration
   ├─ Caller-to-dispatcher speaking ratio
   └─ Silence percentage
```

---

### 1.3 De-identification Features

**What Gets Extracted for De-identification (Without Transcription):**

1. **Audio Markers for PII Removal**
   - Proper noun detection (acoustic patterns)
   - Address patterns (common phoneme sequences)
   - Phone numbers (specific rhythm patterns)
   - Specific location names (acoustic fingerprints)
   
2. **Redaction Method**
   - White noise replacement
   - Silence replacement
   - Tone replacement
   - Spectral masking
   
*Tools*: Pyannote for speaker detection + custom masking algorithms

---

## PART 2: COMPLETE USE CASES & OUTPUTS

### 2.1 Primary Use Cases

#### **1. Emergency Call Triage & Classification**

**Output Type**: Classification Score + Confidence

```
┌─ Medical Emergency (0.92)
│  ├─ Cardiac Event (0.85)
│  ├─ Respiratory Distress (0.78)
│  ├─ Trauma/Bleeding (0.72)
│  └─ Stroke (0.68)
│
├─ Mental Health Crisis (0.88)
│  ├─ Suicidal Intent (0.91)
│  ├─ Homicidal Intent (0.76)
│  ├─ Psychiatric Episode (0.62)
│  └─ Drug-Related (0.59)
│
├─ Physical Threat (0.79)
│  ├─ Assault in Progress (0.81)
│  ├─ Domestic Violence (0.74)
│  ├─ Robbery (0.68)
│  └─ Armed Suspect (0.72)
│
├─ Property/Non-Emergency (0.45)
│  ├─ Burglary
│  ├─ Vandalism
│  └─ Lost Property
│
└─ Administrative (0.32)
   ├─ Caller Education
   ├─ Transferred Call
   └─ System Test
```

**How It Works** (No Transcription):
- Stress detection from vocal features → urgency level
- Medical indicators from audio patterns → medical vs. non-medical
- Threat detection from acoustic events → type of threat
- Conversation pattern analysis → caller state

---

#### **2. Sentiment & Stress Detection**

**Output Type**: Continuous Score (0-1) + Category

```
Stress Level: 0.87 (HIGH) ← From pitch variance, speech rate, tremor
├─ Pitch Variance Score: 0.92 ─┐
├─ Speech Rate Increase: 0.81 ──┤─→ Aggregate Stress
├─ Voice Tremor: 0.88 ─────────┐│
└─ Breathiness: 0.76 ──────────┘└─ ALARM: HIGH STRESS

Emotional State:
├─ Panic: 0.85
├─ Fear: 0.73
├─ Anger: 0.42
└─ Confusion: 0.67

Caller Stability:
├─ Conscious: 0.95
├─ Coherent: 0.72
└─ Cooperative: 0.81
```

---

#### **3. Real-Time Dispatcher Decision Support**

**Output Type**: Recommendations + Alerts

```
PRIORITY ALERT: HIGH MEDICAL URGENCY
├─ Detected: Severe respiratory distress patterns
├─ Recommendation: Dispatch ALS (Advanced Life Support) immediately
├─ Confidence: 0.89
└─ Suggested Questions:
   ├─ "Is the patient conscious?"
   ├─ "What is the breathing rate?"
   └─ "Is there chest pain?"

SECONDARY ALERT: Potential Suicide Risk
├─ Detected: Suicidal intent markers in speech pattern
├─ Recommendation: Activate mental health protocol
└─ Confidence: 0.76
```

---

#### **4. Emergency Call Routing & Queue Prioritization**

**Output Type**: Priority Score + Routing Recommendation

```
Call ID: 911_20250101_001423

Immediate Triage Score: 0.94 → PRIORITY 1 (Life-threatening)
├─ Medical Urgency: 0.96
├─ Caller Stability: 0.72
└─ Resource Availability: Check Advanced Life Support units

Secondary Priority (if Primary unavailable): 0.67 → PRIORITY 2
├─ Caller Distress: 0.88
└─ Can wait for standard response

Routing Decision:
├─ Primary: Medical Dispatch Center
├─ Secondary: Fire Department (mutual aid)
└─ Backup: Police (scene safety)
```

---

#### **5. Quality Assurance & Training**

**Output Type**: Call Quality Score + Training Recommendations

```
DISPATCHER PERFORMANCE METRICS:
├─ Response Time: 2.1 seconds (Good)
├─ Question Effectiveness: 0.78
├─ Caller De-escalation Success: 0.85
├─ Information Collection Completeness: 0.82
└─ Overall Quality Score: 8.2/10

TRAINING RECOMMENDATIONS:
├─ "Improve patience with agitated callers"
│  └─ Evidence: Interrupted caller 3 times (5s into conversation)
├─ "Enhance medical information gathering"
│  └─ Evidence: Missed critical vital signs questions
└─ "Work on de-escalation techniques"
   └─ Evidence: Caller stress increased 0.15 after dispatcher spoke

CALLER SATISFACTION PREDICTION: 0.71 (Moderate)
```

---

#### **6. Speaker Identification & Criminal Investigation**

**Output Type**: Speaker Embedding + Match Score

```
Caller Speaker Profile:
├─ Speaker Embedding: [0.23, 0.45, -0.12, ..., 0.78] (512-dim vector)
├─ Distinctive Characteristics:
│  ├─ Pitch: 120-145 Hz (Male, age 25-35)
│  ├─ Formants: F1=700Hz, F2=1200Hz
│  └─ Voice Quality: Raspy, possible smoker
│
└─ Match Against Known Speakers:
   ├─ Match to Criminal A: 0.92 ✓ HIGH MATCH
   ├─ Match to Criminal B: 0.34
   └─ Match to Persons of Interest: 0.67

ACTION: Flag for investigation team review
```

---

#### **7. System/Infrastructure Monitoring**

**Output Type**: Quality Metrics + Infrastructure Health

```
CALL QUALITY METRICS:
├─ Audio SNR: 12.3 dB (Poor - background noise high)
├─ Clipping Detected: No
├─ Codec Artifacts: Moderate AAC compression
├─ Bandwidth Utilization: 25 kbps
└─ Connection Stability: Intermittent drops (3 times, 0.2s each)

SYSTEM HEALTH:
├─ Processing Latency: 120ms (Good for real-time)
├─ Diarization Error Rate: 8.2%
├─ Model Inference Speed: 1.2x real-time
└─ GPU Memory Usage: 78%

INFRASTRUCTURE ALERT:
├─ High background noise detected → Possible 911 center equipment issue
└─ Recommendation: Check microphone/recording equipment at PSAP#1423
```

---

#### **8. Post-Call Analytics & Insights**

**Output Type**: Structured Report + Aggregate Insights

```
CALL SUMMARY REPORT:

Call Duration: 3m 47s
Caller: 1 (Primary)
Dispatcher: 1 (Officer Johnson)
Emergency Type: Medical - Cardiac

KEY EVENTS:
├─ 0:12 - Caller distress level jumps 0.45
├─ 1:34 - Dispatcher requests vitals (effective question)
├─ 2:01 - Caller stress peaks at 0.94
├─ 3:15 - Breathing pattern normalizes post-dispatcher intervention
└─ 3:47 - Call ended, ambulance dispatched

OUTCOME PREDICTION (48-hour):
├─ Survival Probability: 0.87 (based on audio indicators)
├─ Hospital Admission Likelihood: 0.94
└─ ICU Required: 0.62

POST-CALL INSIGHTS:
├─ Dispatcher intervention effectiveness: 0.82
├─ Caller confidence in help: 0.76 (improved from 0.31)
└─ Critical time saved: ~45 seconds (early triage)
```

---

### 2.2 Secondary Use Cases (Business Intelligence)

#### **9. PSAP Performance Analytics**

```
PSAP Aggregated Metrics (Weekly):

Location: PSAP_123 (Downtown Center)
├─ Total Calls: 1,247
├─ Average Call Duration: 3m 24s
├─ Medical Percentage: 45%
├─ Mental Health Percentage: 18%
├─ Response Time (Average): 2.3s
├─ Triage Accuracy: 0.91
├─ Dispatcher Efficiency: 0.84
└─ Call Completion Rate: 0.98

Trends:
├─ Spike in calls: 22:00-02:00 (nighttime)
├─ High stress calls: Weekend 3x higher
├─ Dispatcher fatigue indicator: Performance dips after 6 hours
└─ Geographic hotspots: 3 areas with 40% of calls

RECOMMENDATIONS:
├─ Increase staffing Friday-Sunday
├─ Implement fatigue management protocols
└─ Deploy mobile units near hotspot areas
```

---

#### **10. Predictive Resource Allocation**

```
DISPATCH RESOURCE PREDICTION (Next 2 hours):

Forecast:
├─ Medical Calls Expected: 34 (±5)
├─ Mental Health Calls: 12 (±3)
├─ Violent Crime Calls: 8 (±2)
└─ Non-Emergency: 15 (±4)

Resource Recommendation:
├─ Advanced Life Support Units: 3 (currently 2) → ADD 1
├─ Mental Health Crisis Teams: 1 (sufficient)
├─ Police Units: 2 (sufficient)
└─ PSAP Staff: Add 1 call-taker (currently at 85% capacity)

Confidence: 0.78
```

---

#### **11. Dangerous Situation Early Warning**

```
ACTIVE RISK DETECTION:

High-Risk Situations Identified:
├─ Situation A: Suicidal Caller with Weapon
│  ├─ Audio Indicators: Suicidal intent (0.91), Muffled sounds (possible weapon)
│  ├─ Risk Level: CRITICAL
│  └─ Action: Immediate police dispatch + mental health team
│
├─ Situation B: Domestic Violence in Progress
│  ├─ Audio Indicators: Violence sounds (0.82), Victim distress (0.87)
│  ├─ Risk Level: HIGH
│  └─ Action: Police dispatch with caution protocol
│
└─ Situation C: Overdose Situation
   ├─ Audio Indicators: Respiratory distress (0.79), Altered consciousness (0.71)
   ├─ Risk Level: HIGH
   └─ Action: Emergency medical dispatch + Naloxone available units

Real-Time Alerts sent to:
├─ Dispatcher screen (Priority display)
├─ Police Command Center
├─ Fire Department
└─ Mental Health Crisis Team
```

---

## PART 3: DATA FLOW & RECORDS PER CALL

### 3.1 How Many Records Per Call?

For a **single 3-minute 911 call**:

#### **Raw Audio Level**
- **1 WAV file** @ 8 kHz mono
  - Size: ~2.9 MB (compressed: ~300-500 KB)
  - Duration: 180 seconds

#### **Bronze Layer (Raw Ingestion)**
```
1 RECORD per call:
{
  "call_id": "911_20250101_001423",
  "psap_id": "PSAP_001",
  "call_start_time": "2025-01-01T14:23:00Z",
  "call_end_time": "2025-01-01T14:26:47Z",
  "duration_seconds": 227,
  "audio_file_path": "s3://911-recordings/2025/01/01/PSAP_001/911_001423.wav",
  "audio_file_size_bytes": 3646400,
  "file_format": "WAV",
  "sample_rate": 8000,
  "channels": 1,
  "bit_depth": 16,
  "metadata": {
    "recording_equipment": "Cisco SIP",
    "transmission_quality": "Good",
    "received_timestamp": "2025-01-01T14:26:50Z"
  },
  "processing_status": "Ingested"
}
```

**Bronze Layer Record Count**: 1 record

---

#### **Silver Layer (Feature Extraction & Diarization)**

```
Multiple Records Generated:

1. DIARIZATION SEGMENTS (per speaker change):
   ~8-12 records per call
   
   Each record:
   {
     "call_id": "911_20250101_001423",
     "segment_id": "seg_001",
     "speaker_label": "Speaker_1",  // or "Speaker_2"
     "start_time_seconds": 0.0,
     "end_time_seconds": 5.3,
     "duration_seconds": 5.3,
     "speaker_confidence": 0.92
   }

2. ACOUSTIC FEATURES (per 100ms window):
   ~2,270 records per call (180 seconds * 10 windows/sec)
   
   Each record:
   {
     "call_id": "911_20250101_001423",
     "timestamp_ms": 0,
     "window_duration_ms": 100,
     "mfcc_1": -500.23,
     "mfcc_2": 245.67,
     // ... MFCCs 3-13
     "pitch_hz": 125.4,
     "pitch_confidence": 0.87,
     "energy_rms": 0.45,
     "zero_crossing_rate": 0.23,
     "spectral_centroid": 2100.5,
     "spectral_rolloff": 4200.3,
     "is_voiced": true,
     "vad_probability": 0.95
   }

3. SPEAKER EMBEDDINGS (per speaker segment):
   ~8-12 records per call
   
   Each record:
   {
     "call_id": "911_20250101_001423",
     "segment_id": "seg_001",
     "speaker_label": "Speaker_1",
     "embedding": [0.12, -0.45, 0.78, ..., 0.23],  // 512 dimensions
     "embedding_model": "ECAPA-TDNN",
     "confidence": 0.92
   }

4. STRESS INDICATORS (per 500ms window):
   ~360 records per call (180 seconds * 2 windows/sec)
   
   Each record:
   {
     "call_id": "911_20250101_001423",
     "timestamp_ms": 0,
     "stress_score": 0.73,
     "pitch_variance": 0.12,
     "speech_rate_increase": 0.08,
     "voice_tremor": 0.15,
     "shimmer": 0.08,
     "jitter": 0.03
   }

5. EMOTION SCORES (per 500ms window):
   ~360 records per call
   
   Each record:
   {
     "call_id": "911_20250101_001423",
     "timestamp_ms": 0,
     "emotion_anger": 0.12,
     "emotion_fear": 0.78,
     "emotion_sadness": 0.45,
     "emotion_surprise": 0.23,
     "emotion_disgust": 0.05,
     "emotion_neutral": 0.15,
     "dominant_emotion": "fear"
   }

6. EVENT DETECTION (per detected event):
   ~5-15 records per call (screaming, shouting, gunshot, etc.)
   
   Each record:
   {
     "call_id": "911_20250101_001423",
     "event_type": "screaming",
     "event_subtype": "high_pitched_scream",
     "start_time_seconds": 45.2,
     "end_time_seconds": 47.8,
     "duration_seconds": 2.6,
     "confidence": 0.89,
     "speaker_label": "Speaker_1"
   }
```

**Silver Layer Record Count**: 
- Diarization: 10 records
- Acoustic Features: 2,270 records
- Speaker Embeddings: 10 records
- Stress Indicators: 360 records
- Emotion Scores: 360 records
- Event Detection: 10 records
- **TOTAL: ~3,020 records per call**

---

#### **Gold Layer (Call-Level Aggregations)**

```
1. CALL CLASSIFICATION RECORD (1 per call):
   {
     "call_id": "911_20250101_001423",
     "emergency_type": "medical",
     "emergency_subtype": "cardiac_event",
     "type_confidence": 0.92,
     "priority_level": 1,
     "triage_category": "Life_Threatening"
   }

2. CALL SUMMARY METRICS (1 per call):
   {
     "call_id": "911_20250101_001423",
     "caller_stress_avg": 0.76,
     "caller_stress_max": 0.94,
     "dispatcher_stress_avg": 0.23,
     "overall_call_stress": 0.67,
     "sentiment_trend": "improving",  // stress decreased over time
     "caller_coherence": 0.72,
     "dispatcher_effectiveness": 0.85,
     "call_duration_seconds": 227,
     "speaking_time_caller": 142,
     "speaking_time_dispatcher": 85,
     "silence_percentage": 3.5
   }

3. SPEAKER PROFILE (1 per unique speaker):
   {
     "call_id": "911_20250101_001423",
     "speaker_label": "Speaker_1",
     "speaker_role": "Caller",
     "average_pitch": 128.5,
     "pitch_range": (115.2, 145.3),
     "speech_rate_wpm": 142,
     "total_speaking_time": 142,
     "pause_count": 18,
     "average_pause_duration": 0.8,
     "emotion_dominant": "fear",
     "estimated_age_range": "25-35",
     "estimated_gender": "male",
     "voice_quality_issues": ["slight_breathing_distress"]
   }

4. INCIDENT RECOMMENDATIONS (1 per call):
   {
     "call_id": "911_20250101_001423",
     "dispatch_recommendation": "Immediate ALS dispatch",
     "priority_recommendation": "LIFE_THREATENING",
     "suggested_responders": ["Ambulance_3", "Fire_2"],
     "suggested_questions": ["Is patient conscious?", "What is breathing rate?"],
     "risk_flags": ["Potential_cardiac", "Respiratory_distress"],
     "confidence": 0.89
   }

5. QUALITY ASSURANCE (1 per call):
   {
     "call_id": "911_20250101_001423",
     "dispatcher_id": "DIS_0456",
     "response_time_seconds": 2.1,
     "question_effectiveness": 0.78,
     "de_escalation_success": 0.85,
     "information_completeness": 0.82,
     "overall_quality_score": 8.2,
     "training_recommendations": ["Improve patience", "Better vital signs questions"]
   }

6. AUDIO QUALITY METRICS (1 per call):
   {
     "call_id": "911_20250101_001423",
     "snr_db": 12.3,
     "clipping_detected": false,
     "codec_artifacts": "moderate",
     "background_noise_level": -25.3,
     "connection_drops": 0,
     "overall_audio_quality": "acceptable"
   }
```

**Gold Layer Record Count**: 6 records per call

---

### 3.2 Total Records Summary Per Call

```
SCALE CALCULATION (Per Single 3-Minute Call):

Bronze Layer:     1 record
Silver Layer:  3,020 records
Gold Layer:       6 records
─────────────────────────
TOTAL:        3,027 records per call

Weekly Volume (for context):
├─ 1.9 million calls/week
├─ 1.9M calls × 3,027 records/call = 5.75 BILLION records/week
└─ If 1 KB per record = 5.75 TB/week of feature data
```

---

## PART 4: COST ANALYSIS - AUDIO VS. TRANSCRIPTION

### 4.1 Why "3x More Expensive" for Audio-Only Approach?

#### **Scenario A: Audio-First (Direct ML on WAV)**

```
FOR 100 MILLION CALLS/YEAR:

1. AUDIO STORAGE & MANAGEMENT
   ├─ 300 TB compressed audio/year (given)
   ├─ S3 storage: 300 TB × $0.023/GB/month × 12 = $828,000/year
   └─ Data transfer for processing: ~$150,000

2. BATCH PROCESSING (FEATURE EXTRACTION)
   ├─ Diarization: Heavy GPU work
   │  └─ 100M calls × 180s × Feature extraction = 15 billion GPU seconds
   │     Cost: 15B GPU-seconds ÷ 3,600 ÷ 365 = 4,687 GPU-years
   │     @ $1.10/GPU-hour (NVIDIA A100) = $50.5M/year
   │
   ├─ Emotion/Stress Detection: Medium GPU
   │  └─ Pre-processing + inference: ~$15M/year
   │
   └─ Event Detection: Light GPU
      └─ ~$8M/year

3. REAL-TIME PROCESSING (STREAMING INFERENCE)
   ├─ Streaming diarization: EXPENSIVE
   │  └─ 1.9M calls/week requires ~500 concurrent GPU streams
   │     Cost: 500 × $1.10/hour × 24h × 52 weeks = $228,000/year per metric
   │
   └─ Real-time emotion: ~$150,000/year

4. MODEL TRAINING (CONTINUOUS IMPROVEMENT)
   ├─ Requires reprocessing ENTIRE audio each time
   ├─ New use case = re-extract features from ALL 300TB
   ├─ Cost per new model: $10-15M (full reprocessing)
   └─ Scaling to multiple models: EXPONENTIAL COST

5. REPEATED PROCESSING
   ├─ Sentiment analysis model → Process all audio
   ├─ Emergency classification → Process all audio AGAIN
   ├─ Dispatcher support → Process all audio AGAIN
   ├─ Risk detection → Process all audio AGAIN
   └─ Each new use case = $8-15M in compute
   
   With 5 use cases = $40-75M in compute alone

TOTAL ANNUAL COST (Audio-First):
├─ Storage: $828,000
├─ Batch Processing: $73.5M
├─ Real-time: $228,000
├─ Model Training: $30M (for multiple models)
└─ Reprocessing Overhead: $50M
═══════════════════════════════
TOTAL: ~$154M/year
```

---

#### **Scenario B: Transcription-First (Audio → Text → ML)**

```
FOR 100 MILLION CALLS/YEAR:

1. AUDIO STORAGE (Same)
   ├─ 300 TB compressed: $828,000/year
   └─ Transfer: $150,000

2. TRANSCRIPTION (ONE-TIME PROCESSING)
   ├─ Using AWS Transcribe Medical + Diarization
   ├─ Cost: $0.024 per minute
   ├─ 100M calls × 3 min × $0.024 = $7.2M/year
   │
   │ OR if using local GPU batch processing:
   ├─ Whisper model (via on-prem GPU)
   ├─ Cost: ~$1M/year (more efficient)
   │
   └─ TOTAL TRANSCRIPTION: $7.2M (outsourced) or $1M (on-prem)

3. TRANSCRIPT STORAGE
   ├─ 100M calls × 3 min × ~25 words/min = 7.5B words
   ├─ As compressed text: ~150 GB
   ├─ S3 storage: 150 GB × $0.023/month × 12 = $41,400/year
   └─ Negligible cost

4. NLP-BASED FEATURE EXTRACTION (MUCH CHEAPER)
   ├─ Sentiment analysis: CPU-based + lightweight models
   │  └─ Cost: ~$1.5M/year
   │
   ├─ Entity extraction (PII, locations): CPU-based
   │  └─ Cost: ~$800K/year
   │
   ├─ Emergency classification: SVM/XGBoost on text features
   │  └─ Cost: ~$500K/year
   │
   └─ Key phrase detection: Pattern matching
      └─ Cost: ~$300K/year

5. MODEL TRAINING (EFFICIENT RETRAINING)
   ├─ Train models on TEXT features (not audio)
   ├─ Text-based training: CPU/small GPU
   ├─ Cost per model: $50K-200K (vs $10-15M with audio)
   │
   └─ Multiple models:
      ├─ Sentiment: $100K
      ├─ Classification: $150K
      ├─ Risk Detection: $200K
      └─ Stress Detection: $150K
      TOTAL: $600K

6. REAL-TIME PROCESSING (EFFICIENT)
   ├─ Streaming transcription: Efficient
   │  └─ Can use CPU + lightweight models
   │  └─ Cost: ~$500K/year
   │
   └─ Real-time NLP inference: Very efficient
      └─ Cost: ~$300K/year

7. REPEATED PROCESSING
   ├─ All downstream models use SAME transcript
   ├─ No re-extraction needed
   ├─ New sentiment model? Use existing transcripts
   ├─ New risk detector? Use existing transcripts
   │
   └─ Cost of adding 5 new models: $500K (training only)
      vs $50-75M with audio re-processing

TOTAL ANNUAL COST (Transcription-First):
├─ Storage (Audio + Text): $828,000 + $41,400 = $869,400
├─ Transcription: $7.2M
├─ Feature Extraction: $3.1M
├─ Model Training: $600K
├─ Real-time Processing: $800K
└─ New Use Case Overhead: ~$100-200K each
═══════════════════════════════
TOTAL: ~$13M/year
```

---

### 4.2 The 3x Factor Breakdown

```
COST RATIO: $154M (Audio) ÷ $13M (Transcription) = 11.8x MORE EXPENSIVE

Why even worse than "3x"?

1. COMPUTE MULTIPLICATION FACTOR
   ─────────────────────────────
   Audio processing requires:
   ├─ Diarization (multiple passes)
   ├─ Spectral analysis
   ├─ Feature extraction windows (1 call = 2,270 feature records)
   ├─ Model inference (per window)
   └─ Latency problem: Need all features for single inference
   
   Transcript processing requires:
   ├─ One transcription pass (done once)
   ├─ Text parsing (negligible cost)
   ├─ NLP inference (linear time, much faster)
   └─ REUSABLE: Same text for 10 different models

2. REPROCESSING PENALTY
   ─────────────────────
   Audio approach:
   ├─ Need new emotion model? Re-extract all 300TB
   ├─ Need new risk detector? Re-extract all 300TB
   ├─ New use case discovered? Re-extract all 300TB
   ├─ Historical analysis needed? Re-extract all 300TB
   └─ 5 new models = 5× full reprocessing
   
   Transcript approach:
   ├─ Need new model? Train on existing text
   ├─ No reprocessing needed
   ├─ Minimal marginal cost
   └─ 5 new models = minimal cost increase

3. GPU EFFICIENCY PROBLEM
   ──────────────────────
   Audio processing is inherently GPU-intensive:
   ├─ Diarization: 60-90% GPU utilization needed
   ├─ Not parallelizable across calls (real-time constraint)
   ├─ Cannot batch efficiently
   └─ Idle GPU time between calls = wasted cost
   
   Transcript processing:
   ├─ CPU-friendly algorithms
   ├─ Highly parallelizable
   ├─ Batching very efficient
   └─ Can share infrastructure with other workloads

4. STORAGE & TRANSFER OVERHEAD
   ───────────────────────────
   Audio: 300 TB/year = expensive
   ├─ Transfer: 300 TB × $0.02/GB = $6M+ in egress
   ├─ Access patterns: Random access for analysis = $$
   └─ Archival: Complex retention policies
   
   Transcripts: 150 GB/year = negligible
   ├─ Transfer: 150 GB = $3K
   ├─ Access patterns: Sequential/indexed = efficient
   └─ Archival: Simple, cheap

5. REAL-TIME LATENCY COST
   ──────────────────────
   For true real-time recommendations to dispatcher:
   
   Audio path (required):
   ├─ Audio stream → Buffer (10-20ms)
   ├─ Diarization inference (500-1000ms)
   ├─ Emotion detection (200-500ms)
   ├─ Risk detection (200-500ms)
   ├─ Recommendation formatting (100ms)
   └─ TOTAL LATENCY: 1-2 seconds (too slow for real-time)
   
   Hybrid path (necessary):
   ├─ Audio stream → Transcription (must still do!) (1-2 seconds)
   ├─ Text → NLP models (100-300ms)
   ├─ Recommendation (100ms)
   └─ TOTAL: 1.2-2.3 seconds
   
   INSIGHT: You MUST transcribe for real-time anyway!
            Transcription is unavoidable for serving layer.
            So audio-only doesn't even eliminate transcription.
            Audio costs ADD ON TOP of transcription costs.

═════════════════════════════════════════════════════════════

FUNDAMENTAL INSIGHT:
───────────────────
The customer's belief that "audio-based training enables real-time voice analysis" is partially correct but EXPENSIVE.

Reality:
├─ Real-time recommendations must be TEXT-based (shown on dispatcher panel)
├─ So real-time path requires: Audio → Transcript → Model → Text display
├─ Training on audio doesn't eliminate the need to transcribe
├─ Training on transcript is MORE efficient + enables reuse
│
└─ Audio-based training adds: Diarization, emotional analysis from acoustic features
   BUT these same features can be extracted from transcript-adjacent metadata:
   ├─ Prosody: Can use transcript timing + delivery speed
   ├─ Emotion: Can use NLP emotion classifiers on text
   ├─ Stress: Can detect from word choice, sentence fragments
   └─ Risk: Can use semantic analysis, not just audio prosody
```

---

## PART 5: COMPLETE DATABRICKS ARCHITECTURE

### 5.1 Architecture Overview

The architecture supports **THREE CONCURRENT PROCESSING PIPELINES**:

```
ARCHITECTURE DIAGRAM (Text Format):

┌─────────────────────────────────────────────────────────────────────────┐
│                    DATA INGESTION LAYER (Source)                         │
│                                                                          │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐     │
│  │   PSAP Centers   │  │   Cloud Storage  │  │   Real-Time      │     │
│  │   (2,000 PSAPs)  │  │   (Azure Blob,   │  │   Call Streams   │     │
│  │   Batch Uploads  │  │   AWS S3)        │  │   (Kafka/Event   │     │
│  │                  │  │                  │  │    Hub)          │     │
│  │   WAV Files      │  │   WAV Files      │  │   Audio Streams  │     │
│  │   (~1.9M calls)  │  │   (300 TB/year)  │  │   (8 kHz mono)   │     │
│  │   /week          │  │                  │  │                  │     │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘     │
│          │                     │                        │               │
└──────────┼─────────────────────┼────────────────────────┼───────────────┘
           │                     │                        │
           v                     v                        v
┌─────────────────────────────────────────────────────────────────────────┐
│            DATABRICKS INGESTION LAYER (Bronze Preparation)              │
│                                                                          │
│  Auto Loader (Spark Structured Streaming)                              │
│  ├─ Detects new WAV files from S3/Blob Storage                        │
│  ├─ Tracks processing state (Delta Lake)                              │
│  ├─ Ingest metadata: file size, arrival time, PSAP ID                 │
│  └─ Landing zone: /mnt/911/raw/incoming                               │
│                                                                          │
│  Kafka Structured Streaming (Real-Time Path)                           │
│  ├─ Receives audio chunks from live 911 calls                         │
│  ├─ Buffers audio data                                                │
│  ├─ Routes to real-time processing pipeline                           │
│  └─ Landing zone: /mnt/911/streaming/raw                              │
│                                                                          │
│  ↓                                                                       │
│  Quality Gate                                                            │
│  ├─ File validation (WAV format, 8 kHz, mono)                         │
│  ├─ Duplicate detection (prevent reprocessing)                        │
│  ├─ Metadata extraction                                               │
│  └─ Rejected files → quarantine table                                │
└─────────────────────────────────────────────────────────────────────────┘
           │                                                 │
           v                                                 v
┌─────────────────────────────────────────┐  ┌──────────────────────────┐
│  BATCH PROCESSING PIPELINE              │  │  STREAMING PIPELINE      │
│  (Historical + Scheduled Batch)         │  │  (Real-Time Analysis)    │
└─────────────────────────────────────────┘  └──────────────────────────┘
           │                                                 │
           v                                                 v
┌─────────────────────────────────────────────────────────────────────────┐
│               BRONZE LAYER (Raw Data Landing - Delta Tables)            │
│                                                                          │
│  Table: bronze.raw_audio_files                                         │
│  ├─ File metadata: call_id, PSAP_id, file_path, size, timestamp      │
│  ├─ One row per call                                                  │
│  ├─ Schema: CallMetadata (see detailed schema below)                  │
│  └─ Storage: Delta format, partitioned by date/PSAP_id               │
│                                                                          │
│  Table: bronze.raw_audio_chunks (Streaming Only)                      │
│  ├─ Audio chunks: 200ms segments from streaming calls                │
│  ├─ Multiple rows per call                                           │
│  ├─ Schema: CallChunk (timestamp, audio_bytes, chunk_seq)            │
│  └─ Storage: Delta format, auto-partitioned by window               │
└─────────────────────────────────────────────────────────────────────────┘
           │                                                 │
           v                                                 v
   ┌──────────────────────────────┐  ┌────────────────────────────────┐
   │  FEATURE EXTRACTION LAYER    │  │  STREAMING FEATURE LAYER       │
   │  (Batch GPU Processing)      │  │  (Micro-Batch GPU Processing) │
   │                              │  │                                │
   │  • Diarization               │  │  • Real-time diarization      │
   │  • Spectral analysis         │  │  • Rolling feature windows    │
   │  • MFCC extraction           │  │  • Streaming embeddings       │
   │  • Speaker embedding         │  │  • Sub-second latency         │
   │  • Stress indicators         │  │  • Partial results available  │
   │  • Emotion detection         │  │                               │
   │  • Event detection           │  │  Technology:                  │
   │                              │  │  • PySpark + PyTorch/TF       │
   │  Technology:                 │  │  • ONNX Runtime (optimized)   │
   │  • RAPIDS GPU                │  │  • GPU batching               │
   │  • PyAudio + librosa         │  │  • Delta Live Tables          │
   │  • PyTorch models            │  │                               │
   │  • Spark GPU clusters        │  │                               │
   └──────────────────────────────┘  └────────────────────────────────┘
           │                                       │
           v                                       v
┌─────────────────────────────────────────────────────────────────────────┐
│          SILVER LAYER (Cleaned, Enriched, Timestamped Features)         │
│                                                                          │
│  Table: silver.diarization_segments                                    │
│  ├─ Per speaker segment: speaker label, timestamps, confidence         │
│  ├─ Multiple rows per call (~8-12)                                     │
│  └─ Used for: Speaker separation, turn analysis                       │
│                                                                          │
│  Table: silver.acoustic_features_windowed                              │
│  ├─ 100ms windows: MFCC, pitch, energy, spectral features            │
│  ├─ ~2,270 rows per call                                              │
│  └─ Used for: Real-time feature monitoring, stress detection          │
│                                                                          │
│  Table: silver.speaker_embeddings                                      │
│  ├─ Speaker vector representations (512-dim)                          │
│  ├─ One per speaker segment (~10 per call)                            │
│  └─ Used for: Speaker identification, matching                        │
│                                                                          │
│  Table: silver.emotion_scores_windowed                                 │
│  ├─ Per 500ms window: anger, fear, sadness, surprise scores           │
│  ├─ ~360 rows per call                                                │
│  └─ Used for: Emotional trajectory, state changes                     │
│                                                                          │
│  Table: silver.stress_indicators_windowed                              │
│  ├─ Per 500ms: stress score, components (pitch var, rate, tremor)    │
│  ├─ ~360 rows per call                                                │
│  └─ Used for: Real-time stress monitoring, alerts                    │
│                                                                          │
│  Table: silver.audio_events                                            │
│  ├─ Detected events: screaming, gunshot, crying, silence              │
│  ├─ 5-15 rows per call                                                │
│  └─ Used for: Risk assessment, emergency classification               │
│                                                                          │
│  Table: silver.transcript (if using hybrid approach)                   │
│  ├─ Full transcript with speaker diarization                          │
│  ├─ One row per speaker segment                                       │
│  └─ Used for: NLP, context, keywords                                  │
│                                                                          │
│  Table: silver.deidentification_metadata                               │
│  ├─ Timestamps and replacements for PII                               │
│  ├─ What was masked, when, confidence score                           │
│  └─ Used for: Audit trail, compliance                                 │
└─────────────────────────────────────────────────────────────────────────┘
           │                      │                         │
           │ Per-Call Level       │ Segment Level       Windowed
           │ Aggregation          │ Aggregation         Analysis
           v                      v                         v
┌─────────────────────────────────────────────────────────────────────────┐
│          GOLD LAYER (Business Logic, Aggregations, ML Features)         │
│                                                                          │
│  TRACK 1: CALL CLASSIFICATION LAYER                                    │
│  ─────────────────────────────────────────────────────                  │
│  Table: gold.call_emergency_classification                             │
│  ├─ One row per call                                                   │
│  ├─ Fields: call_id, emergency_type, subtype, confidence,            │
│  │          priority_level, risk_flags                                 │
│  └─ Used for: Triage, dispatch routing, alerts                        │
│                                                                          │
│  Table: gold.call_summary_metrics                                      │
│  ├─ One row per call                                                   │
│  ├─ Fields: stress_avg/max, coherence, dispatcher_effectiveness      │
│  │          speaking_times, pause_analysis, sentiment_trend           │
│  └─ Used for: Analytics, trending, dashboarding                       │
│                                                                          │
│  Table: gold.speaker_profiles                                          │
│  ├─ One row per speaker per call                                       │
│  ├─ Fields: speaker_id, role, voice_characteristics, emotional_state │
│  │          estimated demographics                                     │
│  └─ Used for: Identification, training, quality assurance             │
│                                                                          │
│  TRACK 2: ML FEATURES FOR MODEL TRAINING                               │
│  ──────────────────────────────────────                                 │
│  Table: gold.ml_training_features                                      │
│  ├─ One row per call                                                   │
│  ├─ Fields: call_id + ALL feature aggregations                        │
│  │          (stress, emotion, prosody, acoustic summary stats)        │
│  │          + labeled target (emergency type, risk level)            │
│  └─ Used for: Model training (Databricks ML Runtime)                  │
│                                                                          │
│  Table: gold.ml_inference_features (Real-Time Track)                  │
│  ├─ Rolling features from partial calls                                │
│  ├─ Continuously updated as call progresses                           │
│  └─ Used for: Real-time predictions to dispatch panel                 │
│                                                                          │
│  TRACK 3: OPERATIONAL DASHBOARDS                                       │
│  ──────────────────────────────────                                     │
│  Table: gold.psap_hourly_metrics                                       │
│  ├─ Aggregated by PSAP, hour                                           │
│  ├─ Fields: call_volume, emergency_distribution, response_times      │
│  │          dispatcher_efficiency, infrastructure_health              │
│  └─ Used for: Operations center dashboard                             │
│                                                                          │
│  Table: gold.dispatcher_performance                                    │
│  ├─ Aggregated per dispatcher                                         │
│  ├─ Fields: response_time, effectiveness, quality_score, training_needs
│  └─ Used for: QA, training, performance management                    │
│                                                                          │
│  TRACK 4: COMPLIANCE & PRIVACY                                         │
│  ───────────────────────────────                                        │
│  Table: gold.deidentified_calls_audit                                  │
│  ├─ One row per call                                                   │
│  ├─ Fields: call_id, pii_redacted_locations, redaction_confidence    │
│  │          timestamp, redaction_method                               │
│  └─ Used for: Compliance, audit, quality checks                       │
│                                                                          │
│  Table: gold.privacy_sensitive_metadata                                │
│  ├─ Encrypted separately                                              │
│  ├─ Access control via Unity Catalog tags                             │
│  └─ Used for: Investigations, authorized access only                  │
└─────────────────────────────────────────────────────────────────────────┘
           │                                                 │
           v                                                 v
┌─────────────────────────────────────────┐  ┌──────────────────────────┐
│  MODEL TRAINING LAYER                   │  │  INFERENCE LAYER         │
│  (Batch, Scheduled)                     │  │  (Real-Time + Batch)     │
│                                         │  │                          │
│  Inputs: gold.ml_training_features      │  │  Inputs:                 │
│  ├─ Feature matrix (labeled data)       │  │  ├─ gold.ml_inference_  │
│  ├─ Balanced sampling from all PSAPs    │  │  │   features           │
│  └─ Time-windowed splits (train/val)    │  │  ├─ Real-time call      │
│                                         │  │  │   streams            │
│  Models Trained:                        │  │  └─ Historical batches  │
│  ├─ Emergency Classification (SVM/XGB)  │  │                          │
│  ├─ Stress Detection (LSTM/Transformer) │  │  Models Deployed:        │
│  ├─ Emotion Classification (CNN/LSTM)   │  │  ├─ MLflow Model        │
│  ├─ Risk Flagging (Random Forest)       │  │  │   Registry           │
│  ├─ Speaker Embedding (Contrastive L.)  │  │  ├─ Batch Inference     │
│  └─ Event Detection (YOLOv8/RNN)        │  │  │   (Scheduled)        │
│                                         │  │  └─ Real-Time Serving   │
│  Artifacts:                             │  │     (REST API)          │
│  ├─ Registered in MLflow               │  │                          │
│  ├─ Model versions tracked             │  │  Latency: <500ms         │
│  ├─ Metrics logged (AUC, F1, etc.)     │  │                          │
│  └─ A/B test enabled                   │  │                          │
└─────────────────────────────────────────┘  └──────────────────────────┘
           │                                                 │
           └─────────────────┬──────────────────────────────┘
                             │
                             v
┌─────────────────────────────────────────────────────────────────────────┐
│          SERVING LAYER (Dispatcher Dashboard + Recommendations)         │
│                                                                          │
│  Real-Time Recommendations Display                                     │
│  ├─ Priority alerts (life-threatening, suicide risk, violence)        │
│  ├─ Suggested questions for dispatcher                                │
│  ├─ Resource recommendations (which units to dispatch)                │
│  ├─ Confidence scores and reasoning                                   │
│  └─ Latency: <2 seconds from call start                               │
│                                                                          │
│  Post-Call Analytics                                                   │
│  ├─ Call quality score                                                │
│  ├─ Dispatcher performance feedback                                   │
│  ├─ Incident summary report                                           │
│  ├─ Outcome predictions (survival, hospitalization risk)              │
│  └─ Training recommendations                                          │
│                                                                          │
│  Integration Points:                                                   │
│  ├─ Viper (911 dispatch software)                                     │
│  ├─ PSAP internal systems                                             │
│  ├─ BI dashboards (Databricks SQL, Tableau)                           │
│  └─ External APIs (if selling as service)                             │
└─────────────────────────────────────────────────────────────────────────┘
           │
           v
┌─────────────────────────────────────────────────────────────────────────┐
│         FEEDBACK LOOP (Continuous Improvement)                          │
│                                                                          │
│  Ground Truth Collection                                                │
│  ├─ Final outcome data (dispatch outcome, hospital records)            │
│  ├─ Dispatcher annotations (was recommendation helpful?)              │
│  ├─ Quality assurance team tags (false positives/negatives)           │
│  └─ Table: gold.call_outcomes                                         │
│                                                                          │
│  Model Performance Monitoring                                           │
│  ├─ Track prediction vs actual                                        │
│  ├─ Detect model drift                                                │
│  ├─ Alert when performance degrades                                   │
│  └─ Table: monitoring.model_performance_log                           │
│                                                                          │
│  Retraining Trigger                                                    │
│  ├─ When drift detected: automatic retraining job                     │
│  ├─ New model validation against holdout set                          │
│  ├─ Approval workflow before deployment                               │
│  └─ Rollback capability if needed                                     │
└─────────────────────────────────────────────────────────────────────────┘

═════════════════════════════════════════════════════════════════════════

KEY ARCHITECTURAL CHARACTERISTICS:

1. DUAL PROCESSING TRACKS
   ├─ Batch (historical processing) - Scales to 100M calls/year
   └─ Streaming (real-time) - <2 second latency

2. MEDALLION ARCHITECTURE + SPECIALTY LAYERS
   ├─ Bronze: Raw audio + metadata
   ├─ Silver: Extracted features + transcripts
   ├─ Gold: Call-level aggregations + ML features + Operational metrics
   └─ Specialty: Model training, inference, monitoring, feedback

3. MULTI-TRACK GOLD LAYER
   ├─ Classification track: What happened?
   ├─ ML features track: Data for model training
   ├─ Operational track: Dashboards, metrics
   └─ Compliance track: Audit, privacy, encrypted

4. GPU EFFICIENCY
   ├─ Batch: Spark GPU clusters (cost-optimized)
   ├─ Streaming: GPU-enabled Spark (auto-scaled)
   └─ Inference: ONNX Runtime (fast, CPU possible for text-based)

5. PRIVACY-FIRST DESIGN
   ├─ Raw audio: Encrypted in S3, restricted access
   ├─ PII: Detected, masked, audit-logged
   ├─ Compliance: Unity Catalog for access control
   └─ Separate encrypted tables for sensitive data
```

---

### 5.2 Detailed Table Schemas

#### **BRONZE LAYER SCHEMAS**

```sql
-- Bronze Layer: Raw Audio File Metadata
CREATE TABLE bronze.raw_audio_files (
  call_id STRING NOT NULL,                           -- Unique call identifier
  psap_id STRING NOT NULL,                           -- Public Safety Answering Point ID
  call_timestamp TIMESTAMP NOT NULL,                 -- When call originated
  call_duration_seconds INT,                         -- Total call length
  s3_file_path STRING NOT NULL,                      -- Full S3/Blob path
  file_size_bytes BIGINT,                            -- Raw file size
  file_format STRING DEFAULT 'WAV',                  -- Audio format
  sample_rate INT DEFAULT 8000,                      -- Hz (typically 8000 for telephony)
  channels INT DEFAULT 1,                            -- Mono=1, Stereo=2
  bit_depth INT DEFAULT 16,                          -- Bits per sample
  encoding STRING,                                   -- PCM, ulaw, alaw
  compression_ratio FLOAT,                           -- Compressed size vs uncompressed
  audio_checksum STRING,                             -- For integrity verification
  recording_equipment STRING,                        -- Type of equipment
  transmission_quality STRING,                       -- Good/Fair/Poor
  received_timestamp TIMESTAMP,                      -- When system received file
  processing_status STRING DEFAULT 'ingested',       -- ingested/queued/processing/completed/failed
  error_message STRING,                              -- If processing failed
  _bronze_ingestion_time TIMESTAMP DEFAULT current_timestamp(),
  _bronze_source_file STRING                         -- Original source file path
)
USING DELTA
PARTITIONED BY (date(call_timestamp), psap_id)
LOCATION 's3://911-databricks-bucket/bronze/raw_audio_files'
```

```sql
-- Bronze Layer: Streaming Audio Chunks
CREATE TABLE bronze.streaming_audio_chunks (
  call_id STRING NOT NULL,                           -- Links to call_id
  chunk_sequence INT NOT NULL,                       -- 0, 1, 2, ... (sequence number)
  chunk_start_offset_ms LONG,                        -- Offset in call
  chunk_duration_ms INT DEFAULT 200,                 -- Duration of this chunk
  audio_bytes BINARY,                                -- Raw PCM audio
  received_timestamp TIMESTAMP,                      -- When chunk arrived
  chunk_sequence_verified BOOLEAN DEFAULT false,     -- All chunks in order?
  _bronze_ingestion_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (window(received_timestamp, "1 minute"), call_id)
LOCATION 's3://911-databricks-bucket/bronze/streaming_chunks'
```

---

#### **SILVER LAYER SCHEMAS**

```sql
-- Silver Layer: Speaker Diarization Segments
CREATE TABLE silver.diarization_segments (
  call_id STRING NOT NULL,
  segment_id STRING NOT NULL,                        -- seg_001, seg_002, etc.
  speaker_label STRING NOT NULL,                     -- Speaker_1, Speaker_2, etc.
  start_time_seconds FLOAT NOT NULL,
  end_time_seconds FLOAT NOT NULL,
  duration_seconds FLOAT,                            -- Calculated
  speaker_confidence FLOAT,                          -- 0.0-1.0 model confidence
  is_speech BOOLEAN,                                 -- Is this segment actual speech?
  utterance_text STRING,                             -- Optional: transcribed text
  utterance_confidence FLOAT,                        -- ASR confidence (if using)
  _silver_processing_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (date(call_id))
LOCATION 's3://911-databricks-bucket/silver/diarization'
TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true')
```

```sql
-- Silver Layer: Acoustic Features (Per 100ms Window)
CREATE TABLE silver.acoustic_features_windowed (
  call_id STRING NOT NULL,
  segment_id STRING NOT NULL,                        -- Links to diarization
  window_timestamp_ms LONG NOT NULL,                 -- Offset from call start
  window_duration_ms INT DEFAULT 100,
  
  -- MFCC Features (Mel-Frequency Cepstral Coefficients)
  mfcc_1 FLOAT, mfcc_2 FLOAT, mfcc_3 FLOAT, mfcc_4 FLOAT, mfcc_5 FLOAT,
  mfcc_6 FLOAT, mfcc_7 FLOAT, mfcc_8 FLOAT, mfcc_9 FLOAT, mfcc_10 FLOAT,
  mfcc_11 FLOAT, mfcc_12 FLOAT, mfcc_13 FLOAT,
  
  -- Pitch & Prosody
  pitch_hz FLOAT,                                    -- Fundamental frequency
  pitch_confidence FLOAT,                            -- Voicing confidence
  pitch_variance FLOAT,                              -- Variation in pitch
  
  -- Energy Features
  energy_rms FLOAT,                                  -- Root Mean Square energy
  energy_normalized FLOAT,                           -- 0.0-1.0 scale
  
  -- Spectral Features
  spectral_centroid FLOAT,                           -- Center of mass of spectrum
  spectral_rolloff FLOAT,                            -- Frequency below 99% of energy
  spectral_flatness FLOAT,                           -- Tonal vs noisy
  zero_crossing_rate FLOAT,                          -- Rate of sign changes
  
  -- Voiced/Unvoiced Detection
  is_voiced BOOLEAN,
  voice_probability FLOAT,                           -- 0.0-1.0
  
  -- Voice Activity Detection
  vad_probability FLOAT,                             -- Probability speech is present
  
  -- Background Characteristics
  noise_floor_db FLOAT,                              -- Estimated noise level
  snr_db FLOAT,                                      -- Signal-to-Noise Ratio
  
  _silver_processing_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (call_id)
LOCATION 's3://911-databricks-bucket/silver/acoustic_features'
TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true')
```

```sql
-- Silver Layer: Emotion Scores (Per 500ms Window)
CREATE TABLE silver.emotion_scores_windowed (
  call_id STRING NOT NULL,
  segment_id STRING,
  window_timestamp_ms LONG NOT NULL,
  window_duration_ms INT DEFAULT 500,
  
  -- Emotion Scores (0.0 - 1.0)
  emotion_anger FLOAT,
  emotion_fear FLOAT,
  emotion_sadness FLOAT,
  emotion_surprise FLOAT,
  emotion_disgust FLOAT,
  emotion_neutral FLOAT,
  emotion_happiness FLOAT,
  
  -- Dominant Emotion
  dominant_emotion STRING,                           -- anger, fear, sadness, etc.
  dominant_emotion_confidence FLOAT,
  
  -- Model Used
  emotion_model_name STRING,                         -- e.g., "wav2vec_emotion_v2"
  emotion_model_version STRING,
  
  -- Additional emotional indicators
  urgency_score FLOAT,                               -- 0.0-1.0 (derived)
  distress_score FLOAT,                              -- 0.0-1.0 (derived)
  
  _silver_processing_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (call_id)
LOCATION 's3://911-databricks-bucket/silver/emotion_scores'
TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true')
```

```sql
-- Silver Layer: Stress Indicators (Per 500ms Window)
CREATE TABLE silver.stress_indicators_windowed (
  call_id STRING NOT NULL,
  segment_id STRING,
  window_timestamp_ms LONG NOT NULL,
  
  -- Composite Stress Score
  stress_score FLOAT,                                -- 0.0-1.0 (aggregated)
  stress_level_category STRING,                      -- LOW, MEDIUM, HIGH, CRITICAL
  
  -- Component Indicators
  pitch_variance_contribution FLOAT,
  speech_rate_increase_contribution FLOAT,
  voice_tremor_contribution FLOAT,
  shimmer_contribution FLOAT,
  jitter_contribution FLOAT,
  breathiness_contribution FLOAT,
  
  -- Raw Measurements
  pitch_variance FLOAT,                              -- std dev of pitch
  speech_rate_wpm FLOAT,                             -- Words per minute (estimated)
  voice_tremor_hz FLOAT,                             -- Tremor frequency
  voice_shimmer_percent FLOAT,                       -- Amplitude variation
  voice_jitter_percent FLOAT,                        -- Period variation
  breathiness_ratio FLOAT,                           -- Spectral breathiness
  
  -- Derived Indicators
  is_hyperventilating BOOLEAN,
  is_crying BOOLEAN,
  is_shouting BOOLEAN,
  breathing_pattern_normal BOOLEAN,
  
  stress_model_name STRING,
  stress_model_version STRING,
  
  _silver_processing_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (call_id)
LOCATION 's3://911-databricks-bucket/silver/stress_indicators'
TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true')
```

```sql
-- Silver Layer: Audio Events Detection
CREATE TABLE silver.audio_events (
  call_id STRING NOT NULL,
  event_id STRING NOT NULL,                          -- event_001, event_002
  event_type STRING NOT NULL,                        -- screaming, gunshot, crying, silence, coughing, etc.
  event_subtype STRING,                              -- More specific: e.g., "high_pitched_scream"
  start_time_seconds FLOAT NOT NULL,
  end_time_seconds FLOAT NOT NULL,
  duration_seconds FLOAT,
  
  speaker_label STRING,                              -- Which speaker? (if applicable)
  confidence FLOAT,                                  -- Model confidence 0.0-1.0
  
  -- For emergency events
  is_emergency_indicator BOOLEAN,                    -- Is this a critical event?
  emergency_severity INT,                            -- 1-5 scale (5 = most critical)
  recommended_action STRING,                         -- e.g., "Immediate police dispatch"
  
  -- Detection model info
  detection_model_name STRING,
  detection_model_version STRING,
  
  _silver_processing_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (call_id)
LOCATION 's3://911-databricks-bucket/silver/audio_events'
TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true')
```

```sql
-- Silver Layer: Speaker Embeddings
CREATE TABLE silver.speaker_embeddings (
  call_id STRING NOT NULL,
  segment_id STRING NOT NULL,
  speaker_label STRING NOT NULL,
  embedding_vector ARRAY<FLOAT>,                     -- 512 dimensions (or configurable)
  embedding_model STRING,                            -- ECAPA-TDNN, x-vector, etc.
  embedding_model_version STRING,
  
  -- Additional speaker info
  speaker_role STRING,                               -- Caller, Dispatcher, Other
  estimated_age_range STRING,                        -- 0-18, 18-35, 35-50, 50-65, 65+
  estimated_gender STRING,                           -- Male, Female, Indeterminate
  
  -- Voice Quality
  voice_clarity_score FLOAT,                         -- 0.0-1.0
  has_accent BOOLEAN,
  accent_region STRING,                              -- Geographic/linguistic origin
  
  _silver_processing_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
LOCATION 's3://911-databricks-bucket/silver/speaker_embeddings'
```

```sql
-- Silver Layer: De-identification Metadata
CREATE TABLE silver.deidentification_metadata (
  call_id STRING NOT NULL,
  redaction_id STRING,                               -- red_001, red_002
  pii_type STRING,                                   -- name, address, phone, ssn, etc.
  start_time_seconds FLOAT,
  end_time_seconds FLOAT,
  detected_pii_value STRING,                         -- The actual value (encrypted in practice)
  redaction_method STRING,                           -- whitenoise, silence, tone
  confidence FLOAT,                                  -- Detection confidence
  
  is_sensitive BOOLEAN,                              -- Requires encryption?
  encryption_key_version INT,                        -- Key management
  
  _silver_processing_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (call_id)
LOCATION 's3://911-databricks-bucket/silver/deidentification'
```

---

#### **GOLD LAYER SCHEMAS**

```sql
-- Gold Layer: Call Emergency Classification
CREATE TABLE gold.call_emergency_classification (
  call_id STRING NOT NULL,
  psap_id STRING NOT NULL,
  call_timestamp TIMESTAMP NOT NULL,
  
  -- Primary Classification
  emergency_type STRING NOT NULL,                    -- medical, mental_health, violence, property, admin, non_emergency
  emergency_subtype STRING,                          -- cardiac, respiratory, suicide, assault, etc.
  type_confidence FLOAT,                             -- Model confidence 0.0-1.0
  
  -- Triage Level
  priority_level INT,                                -- 1=Life-threatening, 2=Urgent, 3=Standard, 4=Low priority
  is_life_threatening BOOLEAN,
  
  -- Risk Flags
  risk_flags ARRAY<STRING>,                          -- [suicide_risk, weapon_present, domestic_violence, etc.]
  risk_flag_confidences MAP<STRING, FLOAT>,          -- Confidence per flag
  
  -- Medical Specific
  medical_emergency_type STRING,                     -- cardiac, respiratory, trauma, stroke, allergic, etc.
  medical_urgency_score FLOAT,                       -- 0.0-1.0
  
  -- Mental Health Specific
  mental_health_crisis_type STRING,                  -- suicide, homicidal, psychiatric, substance, etc.
  mental_health_urgency_score FLOAT,
  
  -- Violence Specific
  violence_type STRING,                              -- assault, robbery, domestic, armed, sexual, etc.
  violence_urgency_score FLOAT,
  suspected_weapon_present BOOLEAN,
  
  -- Recommended Response
  recommended_dispatch_type ARRAY<STRING>,           -- [ambulance, police, fire, mental_health]
  resource_estimation STRUCT<
    ambulance_units_needed INT,
    fire_units_needed INT,
    police_units_needed INT,
    special_services ARRAY<STRING>
  >,
  
  -- Caller State
  caller_consciousness_level FLOAT,                  -- 0.0=unconscious, 1.0=fully alert
  caller_coherence FLOAT,                            -- 0.0=incoherent, 1.0=perfectly clear
  caller_cooperativeness FLOAT,
  
  -- Model Info
  classification_model_name STRING,
  classification_model_version STRING,
  classification_timestamp TIMESTAMP,
  
  -- Quality Metrics
  overall_classification_confidence FLOAT,
  
  -- Audit Info
  reviewed_by_qa_team BOOLEAN DEFAULT false,
  qa_annotation STRING,
  actual_emergency_type STRING,                      -- Ground truth after resolution
  
  _gold_creation_time TIMESTAMP DEFAULT current_timestamp(),
  _gold_last_updated TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (date(call_timestamp), psap_id)
LOCATION 's3://911-databricks-bucket/gold/emergency_classification'
TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true')
```

```sql
-- Gold Layer: Call Summary Metrics
CREATE TABLE gold.call_summary_metrics (
  call_id STRING NOT NULL,
  psap_id STRING NOT NULL,
  call_timestamp TIMESTAMP NOT NULL,
  
  -- Basic Info
  call_duration_seconds INT,
  call_start_time TIME,
  call_end_time TIME,
  
  -- Caller Stress & Emotion
  caller_stress_average FLOAT,                       -- Mean stress over call
  caller_stress_maximum FLOAT,                       -- Peak stress
  caller_stress_minimum FLOAT,
  caller_stress_trend STRING,                        -- increasing, decreasing, stable
  
  -- Caller Emotional State
  caller_dominant_emotion STRING,
  caller_emotion_trajectory ARRAY<STRING>,          -- How emotions changed
  
  -- Caller Coherence & Consciousness
  caller_coherence_average FLOAT,                    -- 0.0=confused, 1.0=clear
  caller_consciousness_average FLOAT,                -- 0.0=unconscious, 1.0=fully alert
  
  -- Dispatcher Performance
  dispatcher_id STRING,
  dispatcher_response_time_seconds FLOAT,            -- Time to first question
  dispatcher_stress_average FLOAT,
  dispatcher_effectiveness_score FLOAT,              -- 0.0-1.0
  dispatcher_de_escalation_success BOOLEAN,
  dispatcher_information_gathering_quality FLOAT,
  
  -- Call Dynamics
  total_speaking_time_caller_seconds INT,
  total_speaking_time_dispatcher_seconds INT,
  total_silence_seconds INT,
  silence_percentage FLOAT,
  
  -- Speaker Interaction
  speaker_turns INT,                                 -- How many times speakers switched
  interruptions INT,                                 -- Times one speaker interrupted
  overlap_segments INT,                              -- Overlapping speech segments
  turn_efficiency_score FLOAT,                       -- 0.0-1.0 (smooth flow)
  
  -- Prosody Characteristics
  average_speech_rate_caller FLOAT,                  -- Words per minute
  average_speech_rate_dispatcher FLOAT,
  average_pitch_caller_hz FLOAT,
  average_pitch_dispatcher_hz FLOAT,
  
  -- Sentiment Summary
  sentiment_score FLOAT,                             -- -1.0=very negative, 0.0=neutral, 1.0=positive
  sentiment_stability FLOAT,                         -- How much did sentiment vary?
  
  -- Overall Assessment
  overall_call_quality_score FLOAT,                  -- 0.0-10.0
  outcome_prediction_quality STRING,                 -- Likely outcome (survival, hospitalization, etc.)
  
  _gold_creation_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (date(call_timestamp), psap_id)
LOCATION 's3://911-databricks-bucket/gold/call_summary_metrics'
TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true')
```

```sql
-- Gold Layer: ML Training Features
CREATE TABLE gold.ml_training_features (
  call_id STRING NOT NULL,
  
  -- Feature Vector (aggregated from silver layer)
  -- ... 100+ feature columns ...
  
  -- Label (Target for supervised learning)
  target_emergency_type STRING,                      -- What it actually was
  target_priority_level INT,
  target_has_suicide_risk BOOLEAN,
  target_has_weapon BOOLEAN,
  target_has_violence BOOLEAN,
  
  -- Ground Truth Source
  ground_truth_source STRING,                        -- QA team, dispatch record, hospital data
  ground_truth_confidence FLOAT,
  
  -- Train/Val/Test Split
  dataset_split STRING DEFAULT 'train',              -- train, validation, test
  training_run_id STRING,                            -- Links to training job
  
  _gold_creation_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
LOCATION 's3://911-databricks-bucket/gold/ml_training_features'
```

```sql
-- Gold Layer: PSAP Operational Metrics (Hourly)
CREATE TABLE gold.psap_hourly_metrics (
  psap_id STRING NOT NULL,
  hour_start TIMESTAMP NOT NULL,
  
  -- Volume Metrics
  total_calls_in_hour INT,
  
  -- Emergency Type Distribution
  medical_calls INT,
  mental_health_calls INT,
  violence_calls INT,
  property_calls INT,
  admin_calls INT,
  non_emergency_calls INT,
  
  -- Response Metrics
  average_dispatcher_response_time_seconds FLOAT,
  median_dispatcher_response_time_seconds FLOAT,
  
  -- Quality Metrics
  average_call_quality_score FLOAT,
  triage_accuracy_percentage FLOAT,
  
  -- Staffing
  active_dispatchers INT,
  calls_per_dispatcher FLOAT,
  average_dispatcher_stress FLOAT,
  
  -- Infrastructure Health
  average_audio_snr_db FLOAT,
  call_processing_success_rate FLOAT,
  failed_triage_attempts INT,
  
  -- Workload Trends
  is_peak_hour BOOLEAN,
  estimated_wait_time_for_new_calls INT,
  
  _gold_creation_time TIMESTAMP DEFAULT current_timestamp()
)
USING DELTA
PARTITIONED BY (date(hour_start), psap_id)
LOCATION 's3://911-databricks-bucket/gold/psap_metrics_hourly'
TBLPROPERTIES ('delta.autoOptimize.optimizeWrite' = 'true')
```

---

### 5.3 Detailed Technology Stack by Layer

```
COMPLETE TECHNOLOGY STACK:

INGESTION LAYER:
├─ Batch: Databricks Auto Loader
├─ Streaming: Kafka / Azure Event Hubs
├─ Protocol: Secure HTTPS/TLS
└─ Auth: Azure AD / AWS IAM

STORAGE LAYER:
├─ Bronze: Delta Lake on S3/Blob Storage (encryption at rest)
├─ Silver: Delta Lake (partitioned + optimized)
├─ Gold: Delta Lake (indexed, clustered)
└─ Archives: S3 Glacier for compliance (7-year retention)

GPU PROCESSING (Feature Extraction):
├─ Batch GPU Cluster:
│  ├─ Instance: AWS p3.8xlarge or Azure ND96asr_v4
│  ├─ GPUs: 8x NVIDIA A100 (40GB each)
│  ├─ Runtime: Databricks Photon + RAPIDS
│  ├─ Frameworks: PyTorch, TensorFlow, ONNX
│  └─ Auto-scaling: 0-20 nodes based on workload
│
├─ Streaming GPU Processing:
│  ├─ Instance: AWS g4dn.12xlarge
│  ├─ GPUs: 4x NVIDIA T4
│  ├─ Runtime: Spark Structured Streaming + CUDA
│  └─ Latency Target: <500ms per inference
│
└─ Diarization Libraries:
   ├─ pyannote.audio (primary)
   ├─ NVIDIA NeMo Framework (alternative)
   └─ SpeechBrain (lightweight)

FEATURE EXTRACTION LIBRARIES:
├─ Audio Processing: librosa, scipy, soundfile
├─ Spectral Analysis: numpy, scipy.signal
├─ DSP: pydub, essentia
├─ Machine Learning: PyTorch, TensorFlow, scikit-learn
└─ Optimization: ONNX Runtime, CuPy

ML MODEL FRAMEWORKS:
├─ Sentiment/Emotion: wav2vec 2.0, HuBERT, Emotion Recognition models
├─ Stress Detection: Custom LSTM/Transformer models
├─ Event Detection: YOLOv8, RetinaNet (adapted for audio spectrograms)
├─ Speaker Diarization: ECAPA-TDNN, x-vector, pyannote models
├─ Classification: XGBoost, LightGBM, SVM (on aggregated features)
└─ Serving: MLflow Model Registry + REST API

TRANSCRIPTION (Hybrid Path):
├─ Option A: Whisper (local GPU) - $1M/year
├─ Option B: AWS Transcribe Medical - $7.2M/year
├─ Option C: Google Speech-to-Text - similar cost
└─ Diarization: Integrated or separate (above models)

REAL-TIME SERVING:
├─ API: Databricks Model Serving (REST)
├─ Latency: <500ms p99
├─ Scaling: Auto-scaling by request volume
├─ Cache: Redis for embeddings/cached predictions
└─ Monitoring: Prometheus + Grafana

DATA GOVERNANCE:
├─ Catalog: Unity Catalog (access control)
├─ PII Detection: Presidio or custom models
├─ Encryption: AES-256 at rest, TLS in transit
├─ Audit: Delta Lake audit logs + CloudTrail
└─ Compliance: HIPAA, PCI-DSS ready

ORCHESTRATION & SCHEDULING:
├─ Batch Jobs: Databricks Workflows
├─ Streaming: Structured Streaming (always-on)
├─ Scheduling: Cron-based (batch feature refresh)
└─ Monitoring: Databricks Job Run logs

ANALYTICS & DASHBOARDS:
├─ BI Tool: Databricks SQL or Tableau
├─ Real-time: Streaming dashboards
├─ Batch: Historical trends
└─ Integration: PSAP systems, Viper dispatch software

FEEDBACK & MONITORING:
├─ Data Drift: Evidently AI or custom jobs
├─ Model Drift: MLflow + custom metric tracking
├─ Retraining: Automated trigger-based jobs
└─ Fallback: Manual override capability for dispatchers
```

---

### 5.4 Processing Workflow - From Call to Recommendation

```
TIMELINE FOR A SINGLE 911 CALL (Real-Time Path):

T=0s: Call received by PSAP
├─ Audio stream begins
├─ Auto Loader detects new stream
└─ Kafka topic receives audio chunks (200ms)

T=0.5s: First features available
├─ Initial diarization (speaker detection)
├─ Pitch & energy extraction
├─ VAD (voice activity detection)
└─ Initial stress indicators: PRELIMINARY

T=1.0s: More data accumulates
├─ MFCC features available
├─ Emotion detection scores: PRELIMINARY
├─ Event detection (screaming, etc.): PRELIMINARY
└─ Stress scores refined: STILL PRELIMINARY

T=1.5s: Integrated feature vector formed
├─ Dispatcher identified (speaker 2)
├─ Caller stress quantified
├─ Medical indicators detectable
└─ Ready for first inference

T=2.0s: FIRST REAL-TIME RECOMMENDATION AVAILABLE
├─ Model inference: "Cardiac event detected (0.87)"
├─ Alert generated: "Possible MI (Myocardial Infarction)"
├─ Suggested question: "Are you experiencing chest pain?"
├─ Resource recommendation: "Dispatch ALS immediately"
└─ DISPLAYED ON DISPATCHER SCREEN
   
   NOTE: At 2 seconds, confidence is moderate (0.78-0.85)
         Recommendation is "best guess" - may refine

T=2.5-3.0s: Dispatcher asks questions
├─ Caller responds
├─ Real-time model updates with new audio
├─ Confidence in classification increases
├─ Recommendations may change
└─ System continuously refines predictions

T=3.0-3.5s: Complete picture emerges
├─ All diarization complete (caller + dispatcher)
├─ Stress trajectory clear
├─ Risk factors identified
├─ Confidence now 0.92+
└─ Final recommendation: "DEFINITE cardiac event"

T=3.47s (END OF CALL): Final Analysis Available
├─ Complete feature set finalized
├─ Post-call QA score: 8.2/10
├─ Dispatcher performance rating: 0.85
├─ Outcome prediction: "Survival probability: 0.87"
├─ Training recommendations generated
└─ All data written to Gold layer

T=3.5-4.5s: Post-Call Processing
├─ De-identification applied (PII redaction)
├─ Call quality metrics calculated
├─ Dispatcher feedback prepared
├─ PSAP metrics updated
└─ Written to gold.call_summary_metrics

CONTINUOUS (During & After):
├─ Monitoring: Model drift detection
├─ Feedback: Actual outcome tracked
├─ Retraining: Triggered when drift detected
└─ Improvement: Models continuously improve
```

---

## PART 6: COMPLETE DETECTION CAPABILITIES

### 6.1 All Detections Mapped to Technology & ML Needs

```
DETECTION MATRIX:

1. EMERGENCY TYPE DETECTION
   ─────────────────────────
   
   A. Medical Emergency Detection
      Detections:
      ├─ Cardiac Event (heart attack, arrhythmia)
      │  Detection: Audio prosody + stress patterns + breathing patterns
      │  ML Needed: Yes (custom model or pre-trained cardiac classifier)
      │  GPU: Yes
      │
      ├─ Respiratory Distress (asthma, COPD, COVID)
      │  Detection: Breathing pattern analysis + wheezing detection
      │  ML Needed: Yes (breathing pattern model + wheeze classifier)
      │  GPU: Yes
      │
      ├─ Stroke (CVA)
      │  Detection: Speech pattern changes + slurred speech (not words!)
      │  ML Needed: Yes (slurring detection from acoustic features)
      │  GPU: Yes
      │
      ├─ Seizure
      │  Detection: Vocalization patterns + loss of coherence
      │  ML Needed: Yes (pattern model)
      │  GPU: Yes
      │
      ├─ Unconsciousness/Altered Mental Status
      │  Detection: Caller unresponsiveness + no speech
      │  ML Needed: No (rule-based: silence > 5s after stimulus)
      │  GPU: No
      │
      ├─ Trauma/Heavy Bleeding
      │  Detection: Panic patterns + "bleeding" context (limited)
      │  ML Needed: Partial (stress detection works, context needs transcript)
      │  GPU: Partial
      │
      ├─ Choking/Airway Obstruction
      │  Detection: Gasping, no coherent speech, distress
      │  ML Needed: Yes (vocalization pattern model)
      │  GPU: Yes
      │
      └─ Poisoning/Overdose
         Detection: Altered consciousness + breathing patterns
         ML Needed: Yes (pattern model)
         GPU: Yes
   
   B. Mental Health Crisis Detection
      Detections:
      ├─ Suicidal Intent/Active Suicidality
      │  Detection: Specific audio patterns + statement phrases
      │  ML Needed: Yes (strong emotional indicators + context)
      │  GPU: Yes (emotion model)
      │  Note: Can work partially on audio (extreme distress), better with transcript
      │
      ├─ Homicidal Intent/Violence Threat
      │  Detection: Aggressive vocal patterns + emotional state
      │  ML Needed: Yes (aggression detection)
      │  GPU: Yes
      │
      ├─ Psychotic Episode
      │  Detection: Incoherence + speech pattern disruption
      │  ML Needed: Yes (coherence model)
      │  GPU: Yes
      │
      ├─ Panic Attack
      │  Detection: Breathing patterns + extreme stress + heart rate indicators
      │  ML Needed: Yes (breathing + stress model)
      │  GPU: Yes
      │
      ├─ Substance Abuse/Intoxication
      │  Detection: Speech slurring + incoherence + emotional state
      │  ML Needed: Yes (slurring + incoherence model)
      │  GPU: Yes
      │
      └─ Severe Anxiety/Hyperventilation
         Detection: Breathing pattern + speech rate increase
         ML Needed: Yes (breathing pattern model)
         GPU: Yes
   
   C. Violence/Crime Detection
      Detections:
      ├─ Domestic Violence in Progress
      │  Detection: Screaming + impact sounds + male aggression indicators
      │  ML Needed: Yes (event detection model + aggression)
      │  GPU: Yes
      │
      ├─ Assault/Battery
      │  Detection: Violence sounds + distress
      │  ML Needed: Yes (violence event model)
      │  GPU: Yes
      │
      ├─ Robbery in Progress
      │  Detection: Fear/panic + threat voice patterns
      │  ML Needed: Partial (emotion works, threat less so without transcript)
      │  GPU: Partial
      │
      ├─ Weapon Presence Indicators
      │  Detection: Gunshot sounds + violent speech patterns
      │  ML Needed: Yes (sound classification)
      │  GPU: Yes
      │
      ├─ Sexual Assault
      │  Detection: Extreme distress + specific event sounds
      │  ML Needed: Yes (distress + event detection)
      │  GPU: Yes
      │
      └─ Kidnapping/Abduction
         Detection: Fear + foreign speaker (if abductor speaks)
         ML Needed: Partial (emotion works, context harder)
         GPU: Partial
   
   D. Environmental/Situational Detection
      Detections:
      ├─ Fire/Explosion
      │  Detection: Background noise + panic
      │  ML Needed: Yes (sound classification for fire/explosion)
      │  GPU: Yes
      │
      ├─ Motor Vehicle Accident
      │  Detection: Specific traffic sounds + crash events
      │  ML Needed: Yes (event detection)
      │  GPU: Yes
      │
      ├─ Drowning/Water Emergency
      │  Detection: Gasping + "water" references (limited without transcript)
      │  ML Needed: Partial (breathing indicators + limited acoustic)
      │  GPU: Partial
      │
      └─ Hazmat/Toxic Exposure
         Detection: Respiratory distress + chemical references (needs transcript)
         ML Needed: Partial (breathing + context needed)
         GPU: Partial

2. SPEAKER CHARACTERISTICS DETECTION
   ──────────────────────────────────
   
   ├─ Speaker Identification
   │  ├─ Caller vs Dispatcher distinction
   │  │  ML: Voice Activity Segmentation (simple)
   │  │  GPU: No (rule-based)
   │  │
   │  └─ Speaker diarization (separate callers if multiple)
   │     ML: Yes (diarization model)
   │     GPU: Yes
   │
   ├─ Estimated Age
   │  ├─ Pitch range + voice quality
   │  └─ ML: Yes (age regression model)
   │     GPU: Yes
   │
   ├─ Estimated Gender
   │  ├─ Pitch + formant analysis
   │  └─ ML: Yes (gender classification)
   │     GPU: Yes (from acoustic features)
   │
   ├─ Speaker Familiarity
   │  ├─ Embedding matching against database
   │  └─ ML: Yes (embedding similarity)
   │     GPU: Yes (if doing real-time)
   │
   └─ Speaker State
      ├─ Conscious vs Unconscious
      │  ML: No (voice presence/absence)
      │  GPU: No
      │
      ├─ Coherent vs Incoherent
      │  ML: Yes (speech pattern analysis)
      │  GPU: Yes
      │
      ├─ Cooperative vs Aggressive
      │  ML: Yes (emotional + prosodic indicators)
      │  GPU: Yes
      │
      └─ Intoxicated vs Sober
         ML: Yes (speech pattern + incoherence model)
         GPU: Yes

3. AUDIO EVENT DETECTION
   ──────────────────────
   
   ├─ Screaming/Shouting
   │  ├─ Intensity + pitch
   │  └─ ML: Yes (event classification)
   │     GPU: Yes
   │
   ├─ Gunshot/Gunfire
   │  ├─ Characteristic impulse response
   │  └─ ML: Yes (sound classification)
   │     GPU: Yes
   │
   ├─ Siren/Alarm
   │  ├─ Frequency pattern recognition
   │  └─ ML: Yes (event detection)
   │     GPU: Yes
   │
   ├─ Crying/Whimpering
   │  ├─ Vocal pattern + frequency
   │  └─ ML: Yes (emotion + event)
   │     GPU: Yes
   │
   ├─ Coughing/Choking
   │  ├─ Impact transients
   │  └─ ML: Yes (event detection)
   │     GPU: Yes
   │
   ├─ Vomiting sounds
   │  ├─ Characteristic sound pattern
   │  └─ ML: Yes (event detection)
   │     GPU: Yes
   │
   ├─ Breaking Glass
   │  ├─ Frequency/energy pattern
   │  └─ ML: Yes (event detection)
   │     GPU: Yes
   │
   ├─ Slamming Door/Impact
   │  ├─ Low-frequency transient
   │  └─ ML: Yes (event detection)
   │     GPU: Yes
   │
   ├─ Vehicle Sounds
   │  ├─ Engine + movement patterns
   │  └─ ML: Yes (classification)
   │     GPU: Yes
   │
   ├─ Sirens/Emergency Vehicles
   │  ├─ Frequency sweep pattern
   │  └─ ML: Yes (event detection)
   │     GPU: Yes
   │
   ├─ Explosion/Blast
   │  ├─ Characteristic broadband sound
   │  └─ ML: Yes (event detection)
   │     GPU: Yes
   │
   ├─ Breathing Patterns (Medical)
   │  ├─ Rate + quality analysis
   │  └─ ML: Yes (pattern model)
   │     GPU: Yes
   │
   ├─ Wheezing
   │  ├─ Musical breathing sounds
   │  └─ ML: Yes (classification)
   │     GPU: Yes
   │
   ├─ Rasp/Stridor
   │  ├─ High-pitched breathing
   │  └─ ML: Yes (classification)
   │     GPU: Yes
   │
   └─ Silence/No Speech
      ├─ Absence of voice activity
      └─ ML: No (rule-based VAD)
         GPU: No

4. EMOTIONAL STATE DETECTION
   ──────────────────────────
   
   ├─ Fear/Panic
   │  ├─ Pitch elevation + speech rate increase + tremor
   │  └─ ML: Yes (emotion model + composite)
   │     GPU: Yes
   │
   ├─ Anger/Aggression
   │  ├─ Lower pitch + high intensity + faster rate
   │  └─ ML: Yes (emotion model)
   │     GPU: Yes
   │
   ├─ Sadness/Depression
   │  ├─ Pitch drop + slower speech + lower energy
   │  └─ ML: Yes (emotion model)
   │     GPU: Yes
   │
   ├─ Calmness/Composure
   │  ├─ Stable pitch + moderate rate + normal stress
   │  └─ ML: Yes (emotion model + inverse)
   │     GPU: Yes
   │
   ├─ Confusion/Disorientation
   │  ├─ Speech rate variation + hesitations + incoherence
   │  └─ ML: Yes (pattern model)
   │     GPU: Yes
   │
   ├─ Shock/Trauma Response
   │  ├─ Sudden pitch/energy changes
   │  └─ ML: Yes (emotion + transition model)
   │     GPU: Yes
   │
   └─ Resignation/Hopelessness
      ├─ Low pitch + slow rate + minimal energy
      └─ ML: Yes (emotion model + composite)
         GPU: Yes

5. HEALTH INDICATOR DETECTION
   ───────────────────────────
   
   ├─ Respiratory Rate (breaths/min)
   │  ├─ Breathing pattern analysis
   │  └─ ML: Yes (pattern extraction)
   │     GPU: No (spectral analysis)
   │
   ├─ Abnormal Breathing Patterns
   │  ├─ Stridor, wheezing, Cheyne-Stokes, etc.
   │  └─ ML: Yes (pattern classification)
   │     GPU: Yes
   │
   ├─ Consciousness Level
   │  ├─ Response to stimulus + voice presence
   │  └─ ML: Partial (mostly rule-based)
   │     GPU: No
   │
   ├─ Altered Mental Status
   │  ├─ Incoherence + speech disruption
   │  └─ ML: Yes (coherence model)
   │     GPU: Yes
   │
   ├─ Pain Indicators
   │  ├─ Vocal patterns + breathing changes
   │  └─ ML: Yes (pain detection model)
   │     GPU: Yes
   │
   └─ Shock/Severe Illness Indicators
      ├─ Extreme stress + breathing changes + loss of control
      └─ ML: Yes (composite model)
         GPU: Yes

6. ENVIRONMENT QUALITY DETECTION
   ───────────────────────────────
   
   ├─ Background Noise Level
   │  ├─ SNR calculation
   │  └─ ML: No (spectral analysis)
   │     GPU: No
   │
   ├─ Noise Type Classification
   │  ├─ Traffic, machinery, music, crowd, etc.
   │  └─ ML: Yes (classification)
   │     GPU: Yes
   │
   ├─ Call Quality Assessment
   │  ├─ Dropouts, clipping, codec artifacts
   │  └─ ML: No (signal processing + rules)
   │     GPU: No
   │
   └─ Location Inference (Limited)
      ├─ Background sounds may suggest location
      └─ ML: Yes (sound classification)
         GPU: Yes (limited value without transcript)

7. DISPATCHER PERFORMANCE DETECTION
   ────────────────────────────────
   
   ├─ Response Time
   │  ├─ Time to first question
   │  └─ ML: No (timestamp analysis)
   │     GPU: No
   │
   ├─ Question Quality
   │  ├─ Information gathering effectiveness (limited without transcript)
   │  └─ ML: Partial (depends on transcript for full assessment)
   │     GPU: No (text-based)
   │
   ├─ De-escalation Success
   │  ├─ Caller stress reduction
   │  └─ ML: Yes (stress trajectory model)
   │     GPU: Yes
   │
   ├─ Dispatcher Stress Level
   │  ├─ Similar to caller stress detection
   │  └─ ML: Yes (stress model)
   │     GPU: Yes
   │
   └─ Call Handling Efficiency
      ├─ Information gathering rate
      └─ ML: Partial (limited without transcript context)
         GPU: No
```

---

### 6.2 Summary Table: ML Required vs. Rule-Based

```
DETECTION CAPABILITIES SUMMARY:

┌────────────────────────────────┬─────────┬──────────┬────────────────────┐
│ Detection Type                 │ ML      │ GPU      │ Transcript Needed  │
├────────────────────────────────┼─────────┼──────────┼────────────────────┤
│ Medical Emergency Classification│ YES     │ YES      │ PARTIAL (better)   │
│ Mental Health Crisis            │ YES     │ YES      │ YES (critical)     │
│ Violence/Crime Detection        │ YES     │ YES      │ PARTIAL (better)   │
│ Stress/Panic Level             │ YES     │ YES      │ NO                 │
│ Emotional State                │ YES     │ YES      │ NO                 │
│ Speaker Diarization            │ YES     │ YES      │ NO                 │
│ Speaker Demographics           │ YES     │ YES      │ NO                 │
│ Speech Quality/Clarity         │ YES     │ MAYBE    │ NO                 │
│ Scream/Shout Detection         │ YES     │ YES      │ NO                 │
│ Gunshot Detection              │ YES     │ YES      │ NO                 │
│ Crying/Whimpering              │ YES     │ YES      │ NO                 │
│ Coughing/Choking               │ YES     │ YES      │ NO                 │
│ Breathing Pattern Analysis     │ YES     │ YES      │ NO                 │
│ Wheezing Detection             │ YES     │ YES      │ NO                 │
│ Pain Indicators                │ YES     │ YES      │ PARTIAL (better)   │
│ Consciousness Level            │ PARTIAL │ NO       │ NO                 │
│ Coherence/Mental Status        │ YES     │ YES      │ YES (much better)  │
│ Intoxication Detection         │ YES     │ YES      │ YES (better)       │
│ Dispatcher Response Time       │ NO      │ NO       │ NO                 │
│ Dispatcher Effectiveness       │ PARTIAL │ NO       │ YES (critical)     │
│ Call Quality/SNR               │ NO      │ NO       │ NO                 │
│ Background Noise Type          │ YES     │ YES      │ NO                 │
│ Multi-speaker Identification   │ YES     │ YES      │ YES (better)       │
│ Call Duration/Timing           │ NO      │ NO       │ NO                 │
│ PII Detection (redaction)      │ PARTIAL │ NO       │ YES (required)     │
└────────────────────────────────┴─────────┴──────────┴────────────────────┘

KEY INSIGHTS:

1. AUDIO-ONLY STRENGTHS:
   ├─ Real-time stress & emotion detection
   ├─ Event detection (screaming, gunshots, etc.)
   ├─ Speaker diarization
   ├─ Breathing pattern analysis
   └─ Prosodic/vocal indicators

2. TRANSCRIPT CRITICAL FOR:
   ├─ Coherence assessment (what they're saying)
   ├─ PII detection (need actual words)
   ├─ Dispatcher effectiveness (what questions asked?)
   ├─ Context understanding (location, situation, specifics)
   ├─ Symptom details (diabetes, medications, allergies, etc.)
   └─ Outcome severity (actual medical details vs. guessing from stress)

3. HYBRID OPTIMAL FOR:
   ├─ Detects: Event + Context
   ├─ Example: "Screaming (audio) + victim saying 'he's stabbing me' (text)"
   ├─ Example: "High stress (audio) + 'I can't feel my left arm' (text)" → Stroke!
   └─ Combines: Acoustic confidence + Semantic context = HIGH ACCURACY

4. GPU REQUIREMENT BREAKDOWN:
   ├─ Absolutely needed: Diarization, emotion, event detection, feature extraction
   ├─ Helpful: Pattern matching, some classification
   └─ Not needed: Simple timing, rule-based detection, text analysis

5. REAL-TIME AVAILABILITY:
   ├─ Immediate (< 200ms): Pitch, energy, VAD, initial stress
   ├─ Early (< 1s): Event detection, emotion, basic diarization
   ├─ Moderate (1-2s): Full feature vector, first predictions
   └─ Final (> call end): Complete analysis with full confidence
```

---

### 6.3 Pre-Trained vs. Custom Models

```
PRE-TRAINED MODELS (Ready to Use):

1. Emotion Recognition
   ├─ Model: wav2vec 2.0 + emotion fine-tune
   ├─ Source: Hugging Face / Meta AI
   ├─ Training: No (pre-trained on 300K+ audio samples)
   ├─ Fine-tuning: OPTIONAL (for 911-specific emotions)
   ├─ Cost: Free (open source)
   └─ Latency: ~100ms per 20s of audio

2. Speaker Diarization
   ├─ Model: pyannote.audio (SEGMENTATION + EMBEDDING)
   ├─ Source: Hugging Face (open source)
   ├─ Training: No (pre-trained on 2000+ hours)
   ├─ Fine-tuning: OPTIONAL (for telephony audio)
   ├─ Cost: Free (open source)
   └─ Latency: ~200ms per minute of audio

3. Stress Detection
   ├─ Model: Acoustic stress classifier (various)
   ├─ Source: Existing research models
   ├─ Training: PROBABLY NEEDED (domain-specific)
   ├─ Fine-tuning: YES (911 calls have unique stress patterns)
   ├─ Cost: $100K-500K to develop custom model
   └─ Latency: ~50ms per window

4. Voice Activity Detection (VAD)
   ├─ Model: Silero VAD or WebRTC VAD
   ├─ Source: Open source
   ├─ Training: No (pre-trained)
   ├─ Fine-tuning: Optional
   ├─ Cost: Free
   └─ Latency: ~10ms

5. Speech-to-Text (Transcription)
   ├─ Model: Whisper (OpenAI) or AWS Transcribe
   ├─ Source: Commercial or open source
   ├─ Training: No
   ├─ Cost: $7.2M/year (AWS) or $1M/year (local Whisper)
   └─ Latency: 1-5 seconds (batch) or real-time (API)

═════════════════════════════════════════════════════════════════════════

CUSTOM MODELS REQUIRED FOR 911:

1. Emergency Type Classification
   ├─ Task: Classify call into medical, mental health, violence, etc.
   ├─ Data Needed: ~10K labeled 911 calls minimum
   ├─ Features: Audio + Diarization + Stress + Events
   ├─ Architecture: XGBoost, LightGBM, or Neural Network
   ├─ Training Time: 2-4 weeks
   ├─ Cost: $50K-150K development
   └─ Accuracy: 85-92% (depending on data quality)

2. Risk Flagging (Suicide, Violence, Medical Urgency)
   ├─ Task: Detect high-risk situations in real-time
   ├─ Data Needed: ~5K high-risk + ~5K normal calls
   ├─ Features: Emotional state + Stress + Events + Context (transcript)
   ├─ Architecture: Random Forest + confidence calibration
   ├─ Training Time: 2-3 weeks
   ├─ Cost: $75K-200K development
   └─ Accuracy: 78-88% (hard problem, imbalanced data)

3. Dispatcher Effectiveness Prediction
   ├─ Task: Score dispatcher performance during call
   ├─ Data Needed: ~10K calls with QA team ratings
   ├─ Features: Response time + Stress reduction + Caller improvement
   ├─ Architecture: Regression model
   ├─ Training Time: 2-3 weeks
   ├─ Cost: $50K-100K development
   └─ Accuracy: R² 0.70-0.85

4. Outcome Prediction (Survival, Hospitalization)
   ├─ Task: Predict likelihood of survival/severe outcome
   ├─ Data Needed: ~10K calls linked to hospital/outcome data
   ├─ Features: Medical indicators from audio + demographics
   ├─ Architecture: Gradient boosting or neural network
   ├─ Training Time: 4-8 weeks
   ├─ Cost: $150K-300K development (most complex)
   └─ Accuracy: AUC 0.75-0.88 (dependent on feature quality)

5. Stress Detector (911-Specific)
   ├─ Task: Quantify caller stress in real-time
   ├─ Data Needed: ~5K calls with manual stress annotations
   ├─ Features: Pitch, rate, energy, tremor, prosody
   ├─ Architecture: LSTM or CNN-LSTM
   ├─ Training Time: 3-4 weeks
   ├─ Cost: $100K-200K development
   └─ Accuracy: Correlation 0.80-0.90

═════════════════════════════════════════════════════════════════════════

LABELED DATA ACQUISITION:

Source 1: Historical 911 Calls
├─ Customer (Tech Company) has 100M historical calls
├─ Challenges: Finding ground truth (actual outcome)
├─ Solution: Match calls to hospital records, dispatch outcomes
├─ Process: 
│  ├─ De-identify
│  ├─ Extract outcomes (via HIPAA-compliant linkage)
│  ├─ QA team annotates subset (5-10K)
│  └─ Use weak supervision for larger set
├─ Cost: $50K-150K for matching + annotation
└─ Timeline: 6-8 weeks

Source 2: Manual Annotation
├─ Process: Hire QA team to listen + annotate
├─ Cost: $50-100 per call (including training annotators)
├─ For 10K calls: $500K-$1M
├─ Time: 3-4 months
└─ Quality: High but expensive

Source 3: Weak Supervision
├─ Use dispatcher notes as labels
├─ Use call duration as proxy for severity
├─ Use keywords from transcript as indicators
├─ Cost: $50K-100K (automated extraction)
├─ Quality: Medium but scalable
└─ Approach: Use for initial model, then refine

Source 4: Active Learning
├─ Train initial model on small labeled set
├─ Have model predict on unlabeled calls
├─ Show high-uncertainty predictions to QA team
├─ QA team labels only uncertain cases
├─ Use for retraining
├─ Cost: $200K-400K over 6 months
├─ Quality: Improves over time
└─ Benefit: More efficient labeling

RECOMMENDED APPROACH:

Phase 1 (Weeks 1-6):
├─ Extract and link 100K historical calls to outcomes
├─ De-identify (automated + manual review)
├─ Have QA team annotate 5K calls (focus on edge cases)
├─ Cost: $150K
├─ Output: 105K weakly-labeled + 5K strongly-labeled

Phase 2 (Weeks 7-12):
├─ Train models on weak labels
├─ Deploy models on new incoming calls
├─ Have QA team annotate 2-3K more calls (high-uncertainty)
├─ Cost: $100K
├─ Output: Improved models + 7-8K strongly-labeled

Phase 3 (Ongoing):
├─ Continuously collect new calls with dispatcher + QA feedback
├─ Use active learning to identify most valuable annotations
├─ Monthly retraining
├─ Cost: $20K/month
├─ Output: Models that improve over time

Total First Year Cost: ~$500K (development + labeling)
```

---

## PART 7: COST-BENEFIT ANALYSIS & RECOMMENDATIONS

### 7.1 Recommended Architecture for Customer

Given all the analysis above, here's my recommendation:

```
ARCHITECTURE DECISION: HYBRID APPROACH (NOT Pure Audio)

RATIONALE:
──────────

Customer's Statement: "Training models on the audio itself is necessary 
                      for the real-time, voice-related nature of their product"

Reality Check:
├─ Real-time recommendations shown on SCREEN → TEXT-based anyway
├─ Transcription is NECESSARY for serving layer
├─ Pure audio approach: 11.8x more expensive ($154M vs $13M)
├─ Training models on audio + transcript is ACTUALLY BEST (why?)
│  └─ Audio provides: Emotional state, stress, event timing
│  └─ Transcript provides: Context, specifics, outcome predictors
│  └─ Combined: Highest accuracy at lowest cost
│
└─ Audio-first belief is BASED ON MISUNDERSTANDING:
   └─ Can we train ON audio? Yes (but expensive)
   └─ Do we NEED to train on audio for real-time? NO
   └─ Can we do real-time without transcription? NO (contradiction!)

RECOMMENDED HYBRID ARCHITECTURE:

┌─────────────────────────────────────────────────────┐
│    DUAL-TRACK PROCESSING (Not Either/Or)            │
│                                                       │
│  TRACK A: AUDIO ANALYSIS (Real-time capable)         │
│  ├─ Diarization: 200ms latency                       │
│  ├─ Stress/Emotion: Real-time per window             │
│  ├─ Event Detection: Real-time (screaming, etc.)     │
│  ├─ Breathing Analysis: Real-time                    │
│  └─ Output: Acoustic features + embeddings           │
│                                                       │
│  TRACK B: TRANSCRIPTION (Fast enough for real-time)  │
│  ├─ Use: Whisper local GPU (fastest)                │
│  ├─ Latency: 1-2 seconds (rolling transcription)     │
│  ├─ Parallel: Transcribe while analyzing audio      │
│  └─ Output: Text + timestamps                        │
│                                                       │
│  TRACK C: NLP ANALYSIS (CPU-fast)                    │
│  ├─ Sentiment from transcript                        │
│  ├─ Context extraction (location, situation)         │
│  ├─ Symptom keywords                                 │
│  └─ Output: Text features                            │
│                                                       │
│  FUSION LAYER:                                        │
│  ├─ Combine: Acoustic + Transcript + NLP features   │
│  ├─ Feed to: Ensemble models                         │
│  ├─ Output: Emergency classification + Risk scores  │
│  └─ Latency: 2-2.5 seconds (dispatcher alert)       │
└─────────────────────────────────────────────────────┘

WHY THIS IS SUPERIOR:

1. BEST OF BOTH WORLDS
   ├─ Audio: Immediate stress/emotion signals
   ├─ Transcript: Context, specifics, accuracy
   └─ Combined: Highest confidence predictions

2. COST-EFFECTIVE
   ├─ Not 11.8x more expensive ($154M)
   ├─ Instead: $15-20M/year (hybrid vs $13M pure transcription)
   ├─ Marginal cost: $2-7M for audio analysis capabilities
   └─ ROI: Better predictions → better outcomes

3. REAL-TIME FEASIBLE
   ├─ Target latency: 2-2.5 seconds (acceptable)
   ├─ Parallel processing: Audio + Transcript simultaneously
   ├─ Incremental: First recommendation possible at 1.5s
   └─ Refinement: Confidence improves as call progresses

4. ADDRESSES CUSTOMER CONCERNS
   ├─ "We need audio analysis" ✓ (we do it)
   ├─ "Real-time voice product" ✓ (can do it)
   ├─ "Training on voice essential" ✓ (included + helpful)
   └─ "BUT more cost-effective than pure audio" ✓ (real)

5. FUTURE-PROOF
   ├─ Can add multimodal models later
   ├─ Can upgrade to streaming LLMs
   ├─ Foundation for AI assistant to dispatcher
   └─ Scalable to other use cases

SAMPLE COST PROJECTION (Year 1):

┌──────────────────────────────────────────────────────┐
│  HYBRID ARCHITECTURE - ANNUAL COST (100M calls)       │
├──────────────────────────────────────────────────────┤
│  Storage (Audio + Logs):              $1.0M          │
│  Ingestion (Auto Loader + Streaming): $0.5M          │
│  Transcription (Whisper local):       $1.0M          │
│  Audio Feature Extraction:            $8.0M          │
│  NLP Feature Extraction:              $1.5M          │
│  Model Training (custom):             $2.0M          │
│  Real-time Serving:                   $1.0M          │
│  Operational Dashboard:               $0.5M          │
│  Governance/Compliance:               $0.5M          │
├──────────────────────────────────────────────────────┤
│  TOTAL:                               $16.0M         │
└──────────────────────────────────────────────────────┘

Compare to:
├─ Pure audio approach: $154M (NOT feasible)
├─ Pure transcript approach: $13M (loses real-time audio signals)
└─ This hybrid approach: $16M (GOLDILOCKS solution)

IMPLEMENTATION TIMELINE:

Month 1-2: Setup
├─ Databricks environment
├─ Storage + Governance
├─ Data pipeline (ingestion)
└─ Cost: $200K

Month 3-4: Audio Processing MVP
├─ Diarization pipeline
├─ Basic feature extraction
├─ Batch processing for historical data
└─ Cost: $300K

Month 5-6: Model Training
├─ Acquire labeled data (5-10K calls)
├─ Train emergency classification model
├─ Train stress detection model
└─ Cost: $400K

Month 7-8: Real-Time Streaming
├─ Streaming ingestion setup
├─ Real-time feature extraction (GPU)
├─ Real-time model serving
└─ Cost: $300K

Month 9-12: Production Deployment + Refinement
├─ Integrate with dispatch systems
├─ Feedback collection
├─ Model improvements
├─ Scale to multiple PSAPs
└─ Cost: $400K

Total Year 1 Development: $1.6M (non-recurring)
Year 1 Operations: $16M
Year 2+ Operations: $15M (declining as investments amortize)
```

---

## PART 8: SUMMARY & NEXT STEPS

### 8.1 Key Findings Summary

```
COMPLETE SUMMARY:

1. FEATURES EXTRACTABLE FROM AUDIO DIRECTLY (Without Transcription):
   ✓ Stress levels and trajectories
   ✓ Emotional state (fear, panic, anger, sadness)
   ✓ Speaker diarization (who's speaking when)
   ✓ Breathing patterns and medical indicators
   ✓ Event detection (screaming, gunshots, crying, etc.)
   ✓ Voice quality metrics (SNR, clipping, artifacts)
   ✓ Speech rate, pitch, energy, prosody features
   ✓ Speaker demographics (estimated age, gender)
   ✓ Pain indicators, consciousness level signals
   
2. FEATURES REQUIRING TRANSCRIPTION:
   ✗ Coherence assessment (what they're saying)
   ✗ PII detection (names, addresses, phone numbers)
   ✗ Dispatcher effectiveness (what questions asked)
   ✗ Specific symptoms (chest pain, difficulty breathing, etc.)
   ✗ Context understanding (location, situation details)
   ✗ Outcome severity (actual medical specifics)
   ✗ Risk assessment confidence (needs context)

3. USE CASES DELIVERABLE:
   ✓ Emergency triage and classification (with caveats)
   ✓ Real-time stress/emotion alerts
   ✓ Speaker identification and diarization
   ✓ Quality assurance and dispatcher training
   ✓ Post-call analytics and outcome tracking
   ✓ Event detection (violence, medical, etc.)
   ✓ PSAP operational metrics
   ✓ Predictive resource allocation
   
4. COST REALITY:
   • Pure audio ML: $154M/year (11.8x more expensive)
   • Transcription only: $13M/year (baseline)
   • Recommended hybrid: $16M/year (just 23% more, 100% better)
   
5. REAL-TIME FEASIBILITY:
   • Real-time without transcription: IMPOSSIBLE (final serving needs text)
   • Real-time with audio analysis: NECESSARY (emotional state signals)
   • Realistic latency: 2-2.5 seconds (acceptable for dispatcher)
   • First preliminary recommendation: 1-1.5 seconds

6. RECORDS PER CALL:
   • Bronze: 1 record
   • Silver: ~3,020 records (features + segments)
   • Gold: 6 records (aggregated)
   • Weekly (1.9M calls): 5.75B records total
   • Daily storage growth: ~250-500 GB feature data

7. MODELS NEEDED (Year 1):
   Pre-trained (free/cheap):
   ├─ Emotion recognition (wav2vec + fine-tune)
   ├─ Speaker diarization (pyannote.audio)
   ├─ Voice activity detection (Silero VAD)
   └─ Transcription (Whisper)
   
   Custom trained ($500K-1M):
   ├─ Emergency type classification
   ├─ Stress detection (911-specific)
   ├─ Risk flagging (suicide, violence)
   ├─ Dispatcher effectiveness
   └─ Outcome prediction

8. LABELED DATA:
   • Need: ~10K-15K manually annotated 911 calls
   • Source: Historical calls + outcome linkage
   • Cost: $200K-500K (acquisition + annotation)
   • Timeline: 3-6 months

9. GPU REQUIREMENTS:
   • Batch processing: 8x A100 (40GB) clusters
   • Streaming: 4x T4 GPU clusters
   • Inference: Can use CPU for text-based, GPU for audio
   • Annual GPU cost: ~$8-10M

10. ARCHITECTURE LAYERS:
    Bronze: Raw audio + metadata (1 table, 1 record/call)
    Silver: Features + segments (6 tables, 3,020 records/call)
    Gold: Aggregations + ML features (6+ tables, 6+ records/call)
    
    Plus: Model training layer, inference layer, feedback loop

11. DEPLOYMENT:
    Batch: Daily processing of historical records
    Streaming: Real-time processing of live calls
    Both: Full medallion architecture on Databricks
```

---

### 8.2 Recommended Next Steps

```
IMMEDIATE ACTIONS (Week 1):

1. Stakeholder Alignment Meeting
   ├─ Present hybrid architecture findings
   ├─ Explain why pure audio is NOT feasible
   ├─ Show cost differential ($154M vs $16M)
   ├─ Get buy-in on transcription inclusion
   └─ Decision: Proceed with hybrid or explore pure audio further?

2. Data Assessment
   ├─ Audit available 911 call repository
   ├─ Sample 100 calls to assess quality
   ├─ Determine outcome data availability
   ├─ Estimate labeling effort
   └─ Output: Data readiness report

3. Databricks Environment Setup
   ├─ Provision Databricks workspace
   ├─ Set up Unity Catalog
   ├─ Configure storage (S3/Blob)
   ├─ Establish governance framework
   └─ Cost: ~$20K setup + $50K/month ops

SHORT-TERM (Weeks 2-6):

1. Build Ingestion Pipeline
   ├─ Auto Loader for batch 911 files
   ├─ Kafka for real-time streaming
   ├─ Quality validation gates
   └─ Cost: 1-2 engineers, 4 weeks

2. Deploy Pre-Trained Models
   ├─ Speaker diarization (pyannote)
   ├─ Emotion detection (wav2vec)
   ├─ VAD (Silero)
   ├─ Test on sample data
   └─ Cost: 1 ML engineer, 2-3 weeks

3. Build Feature Extraction
   ├─ Acoustic features (librosa)
   ├─ Stress indicators (custom)
   ├─ Event detection (pre-trained YOLOv8)
   ├─ Test end-to-end on historical calls
   └─ Cost: 2 engineers, 4 weeks

MID-TERM (Weeks 7-12):

1. Label Training Data
   ├─ Acquire 5-10K labeled calls
   ├─ Link to ground truth outcomes
   ├─ Train QA team
   └─ Cost: $200K + 2 engineers

2. Train Custom Models
   ├─ Emergency classification model
   ├─ Stress detector
   ├─ Risk flagging model
   ├─ Initial accuracy ~85-88%
   └─ Cost: 2 ML engineers, 6 weeks

3. Build Real-Time Serving
   ├─ Databricks Model Serving API
   ├─ Latency optimization
   ├─ Test with simulated calls
   └─ Cost: 1-2 engineers, 4 weeks

LONG-TERM (Months 4-12):

1. Pilot with Friendly PSAP
   ├─ Deploy to 1-2 willing PSAPs
   ├─ Collect dispatcher feedback
   ├─ Monitor model performance
   ├─ Gather outcomes for feedback loop
   └─ Duration: 8-12 weeks

2. Feedback Loop Implementation
   ├─ Establish outcome tracking process
   ├─ Collect QA team annotations on new calls
   ├─ Implement continuous retraining
   ├─ Improve models monthly
   └─ Cost: Ongoing

3. Scale to Multiple PSAPs
   ├─ Expand from 1-2 to 10-50 PSAPs
   ├─ Build operational dashboards
   ├─ Establish support processes
   └─ Finalize pricing model

TOTAL FIRST YEAR INVESTMENT:

Development:    $1.6M
Operations:     $16.0M (system runtime)
Infrastructure: $0.5M (Databricks, compute)
─────────────────────────
TOTAL:          $18.1M

Expected Outcome by End of Year 1:
├─ Operational system handling 100M calls/year
├─ 85-92% accuracy on emergency classification
├─ <2.5 second latency for real-time alerts
├─ Deployed to 2-10 PSAPs
├─ Initial outcome data showing 10-15% improvement in dispatch efficiency
└─ Foundation for AI-assisted dispatcher assistant

Cost per call (at scale, Year 2+):
├─ Processing: $0.16/call
├─ Storage: $0.01/call
├─ Model maintenance: $0.02/call
├─ Total: $0.19/call (~$19M for 100M calls)
```

---

## CONCLUSION

This comprehensive architecture provides a **production-ready blueprint** for building voice analytics systems on Databricks that can:

✓ **Process 100M calls/year** in both batch and real-time modes
✓ **Extract 3,000+ features** per call without relying solely on transcription
✓ **Deliver real-time recommendations** in 2-2.5 seconds with 85-92% accuracy
✓ **Cost $16M/year** (not $154M) through hybrid audio + transcript approach
✓ **Scale from 2,000 PSAPs** with governance-first design
✓ **Continuously improve** through automated feedback loops and retraining

The key insight: **Pure audio analysis is theoretically possible but economically infeasible**. The hybrid approach using both audio acoustic features AND rapid transcription provides superior accuracy, cost-effectiveness, and real-time performance.

