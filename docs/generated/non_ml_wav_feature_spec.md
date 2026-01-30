<!--
AUTO-GENERATED FILE. DO NOT EDIT BY HAND.
Source of truth: voice_audio/spec/feature_spec.py
Regenerate: python3 -m voice_audio.spec.generate_docs
-->

## Non-ML WAV Feature Spec (DSP + Heuristics)

This document describes **all features computed without machine learning** by `voice_audio/extraction/extract.py`.

### Key notes

- **Non-ML only**: everything here is pure DSP, thresholds, and simple heuristics.
- **Heuristic detections** (e.g., `siren_detected`) are rule-based and should be tuned per domain.
- **ML-only fields** (diarization, ASR keywords, emotion, incident types) are listed at the end.

### Category: `background`

#### `siren_detected`

- **Type**: `BOOLEAN`
- **What**: Rule-based siren detector flag.
- **Why it matters for 911**: Siren presence may indicate responders on scene or an emergency environment.
- **How to compute (non-ML)**: Check mid-band power ratio and modulation energy in 0.5–5 Hz.
- **Notes**: Heuristic; tune thresholds per dataset.

#### `traffic_detected`

- **Type**: `BOOLEAN`
- **What**: Rule-based traffic/noise detector flag.
- **Why it matters for 911**: Traffic noise lowers SNR and can mask breathing/voice signals.
- **How to compute (non-ML)**: Heuristic from spectral flatness, centroid, and low-band power ratio.

#### `music_detected`

- **Type**: `BOOLEAN`
- **What**: Rule-based music detector flag.
- **Why it matters for 911**: Music/TV can confuse operators and models; impacts intelligibility.
- **How to compute (non-ML)**: Heuristic from band power + presence of estimated tempo.

#### `tv_radio_detected`

- **Type**: `BOOLEAN`
- **What**: Rule-based TV/radio detector flag (subset of music-like).
- **Why it matters for 911**: TV audio is common background in calls; impacts speech/breathing analysis.
- **How to compute (non-ML)**: Heuristic derived from music_detected plus low spectral flatness.

#### `indoor_detected`

- **Type**: `BOOLEAN`
- **What**: Rule-based indoor indicator flag.
- **Why it matters for 911**: Indoor acoustics differ (echo/reverb) and change background noise types.
- **How to compute (non-ML)**: Heuristic: echo_detected and not traffic_detected.

#### `background_sound_id`

- **Type**: `STRING`
- **What**: Coarse background label (SIREN/MUSIC/TRAFFIC_NOISE/QUIET/UNSPECIFIED).
- **Why it matters for 911**: Simple summarization for dashboards and filtering.
- **How to compute (non-ML)**: Rule-based combination of background flags and silence ratio.
- **Notes**: Non-ML heuristic; use as a coarse tag.

### Category: `compat`

#### `spectral_centroid_mean`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for spectral_centroid_hz_mean.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: spectral_centroid_mean := spectral_centroid_hz_mean.

#### `spectral_centroid_std`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for spectral_centroid_hz_std.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: spectral_centroid_std := spectral_centroid_hz_std.

#### `spectral_rolloff_mean`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for spectral_rolloff_hz_mean.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: spectral_rolloff_mean := spectral_rolloff_hz_mean.

#### `spectral_rolloff_std`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for spectral_rolloff_hz_std.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: spectral_rolloff_std := spectral_rolloff_hz_std.

#### `bandwidth`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for spectral_bandwidth_hz_mean.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: bandwidth := spectral_bandwidth_hz_mean.

#### `flux`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Alias for spectral_flux_mean.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: flux := spectral_flux_mean.

#### `flatness`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Alias for spectral_flatness_mean.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: flatness := spectral_flatness_mean.

#### `mfcc_mean`

- **Type**: `ARRAY<FLOAT?>`
- **Unit**: `a.u.`
- **What**: Vector of MFCC means [1..n_mfcc].
- **Why it matters for 911**: Convenient packing of MFCC mean coefficients.
- **How to compute (non-ML)**: Collect mfcc_{i}_mean for i=1..n_mfcc.

#### `mfcc_std`

- **Type**: `ARRAY<FLOAT?>`
- **Unit**: `a.u.`
- **What**: Vector of MFCC std-dev [1..n_mfcc].
- **Why it matters for 911**: Convenient packing of MFCC std coefficients.
- **How to compute (non-ML)**: Collect mfcc_{i}_std for i=1..n_mfcc.

#### `pitch_mean`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for pitch_hz_mean.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: pitch_mean := pitch_hz_mean.

#### `pitch_std`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for pitch_hz_std.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: pitch_std := pitch_hz_std.

#### `pitch_vibrato_freq`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for vibrato_frequency_hz.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: pitch_vibrato_freq := vibrato_frequency_hz.

#### `tempo`

- **Type**: `FLOAT`
- **Unit**: `BPM`
- **What**: Alias for tempo_bpm_est.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: tempo := tempo_bpm_est.

#### `hnr`

- **Type**: `FLOAT`
- **Unit**: `dB`
- **What**: Alias for hnr_db_mean.
- **Why it matters for 911**: Matches common schema naming.
- **How to compute (non-ML)**: hnr := hnr_db_mean.

### Category: `core`

#### `path`

- **Type**: `STRING`
- **What**: Filesystem path of the WAV analyzed.
- **Why it matters for 911**: Traceability and auditability for call QA, replay, and downstream pipelines.
- **How to compute (non-ML)**: Provided by input; not computed from signal.

#### `sample_rate`

- **Type**: `INT`
- **Unit**: `Hz`
- **What**: Samples per second from the WAV header.
- **Why it matters for 911**: Telephony often uses 8 kHz; many features depend on SR for correct units.
- **How to compute (non-ML)**: Read from WAV header (stdlib `wave`).

#### `channels`

- **Type**: `INT`
- **What**: Number of audio channels (1=mono, 2=stereo).
- **Why it matters for 911**: 911 audio is typically mono; stereo may indicate split channels or unusual capture.
- **How to compute (non-ML)**: Read from WAV header.

#### `bit_rate`

- **Type**: `INT`
- **Unit**: `bits/sec`
- **What**: Bitrate for PCM WAV: sample_rate * channels * bits_per_sample.
- **Why it matters for 911**: Sanity check audio encoding quality; helps detect unexpected formats.
- **How to compute (non-ML)**: Derived from WAV header fields.

#### `duration_sec`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Audio duration in seconds.
- **Why it matters for 911**: Basic call metadata; normalizes counts into rates; supports SLA analytics.
- **How to compute (non-ML)**: nframes / sample_rate from WAV header.

#### `num_samples`

- **Type**: `INT`
- **Unit**: `samples`
- **What**: Number of mono samples analyzed (after downmix if stereo).
- **Why it matters for 911**: Debugging and validating signal alignment and truncation.
- **How to compute (non-ML)**: Length of decoded PCM sample array.

#### `audio_bytes_base64`

- **Type**: `STRING`
- **What**: Base64-encoded WAV bytes (optional; large).
- **Why it matters for 911**: Allows embedding raw audio into JSON rows for debugging or transport.
- **How to compute (non-ML)**: Read file bytes then base64-encode (only when enabled).
- **Notes**: Only present when `--include-audio-bytes` is used.

#### `psap_location`

- **Type**: `STRING`
- **What**: PSAP/call-center location tag (metadata, not from audio).
- **Why it matters for 911**: Supports grouping by site for quality monitoring and drift analysis.
- **How to compute (non-ML)**: Provided by CTI/metadata or via CLI flag `--psap-location`.
- **Notes**: Optional; only present if provided as metadata.

### Category: `diarization`

#### `diarization_enabled`

- **Type**: `BOOL`
- **What**: Whether lightweight diarization was computed for this row.
- **Why it matters for 911**: Enables speaker-turn structure (who spoke when) without requiring ML diarization.
- **How to compute (non-ML)**: Set true when extractor runs MFCC+VAD+k-means diarization; otherwise false.
- **Notes**: This is a non-ML baseline diarizer; it can be confounded by noise/sirens and does not model overlap.

#### `diarization_num_speakers_est`

- **Type**: `INT`
- **Unit**: `count`
- **What**: Estimated number of speakers (clusters) in the recording.
- **Why it matters for 911**: Quantifies call complexity (caller/dispatcher/bystanders) and supports attribution analytics.
- **How to compute (non-ML)**: Cluster MFCC vectors on non-silent frames with k-means; optionally auto-select K.

#### `diarization_speaker_ids`

- **Type**: `ARRAY[STRING]`
- **What**: Anonymous speaker IDs for this call (e.g., SPEAKER_0..).
- **Why it matters for 911**: Supports attribution without storing speaker identity/PII.
- **How to compute (non-ML)**: Generated from cluster indices sorted by speaking time.

#### `diarization_speaker_durations_sec`

- **Type**: `ARRAY[FLOAT]`
- **Unit**: `sec`
- **What**: Total per-speaker speaking time (seconds) aligned to diarization_speaker_ids.
- **Why it matters for 911**: Identifies dominant speaker(s) and supports coaching/interaction metrics.
- **How to compute (non-ML)**: Count frames assigned to each speaker label and multiply by hop duration.

#### `diarization_speaker_time_ratio`

- **Type**: `ARRAY[FLOAT]`
- **Unit**: `ratio`
- **What**: Per-speaker speaking time ratio vs total call duration (seconds/seconds).
- **Why it matters for 911**: Normalizes speaker talk-time across calls.
- **How to compute (non-ML)**: diarization_speaker_durations_sec / duration_sec.

#### `diarization_segments`

- **Type**: `ARRAY[OBJECT]`
- **What**: Speaker segment list with speaker_id, start_sec, end_sec, duration_sec.
- **Why it matters for 911**: Enables building speaker timelines and per-speaker summaries.
- **How to compute (non-ML)**: Run-length encode per-frame labels; convert frame indices to seconds.
- **Notes**: Single-label per time step; overlapping speech is not represented.

#### `diarization_speaker_trajectory`

- **Type**: `ARRAY[INT|NULL]`
- **What**: Downsampled speaker index over time (aligned to trajectory_hz); null when non-speech.
- **Why it matters for 911**: Useful for plotting and quick timeline analytics without storing all frame-level labels.
- **How to compute (non-ML)**: Downsample per-frame labels using the same step as pitch/energy trajectories.
- **Notes**: Only present when diarization trajectory output is enabled (large).

### Category: `environment`

#### `echo_score`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Heuristic echo score from long-lag autocorrelation (50–200 ms).
- **Why it matters for 911**: Echo/reverb can indicate speakerphone/room acoustics and harm ASR intelligibility.
- **How to compute (non-ML)**: Compute normalized autocorrelation; take max in 50–200 ms window.

#### `echo_detected`

- **Type**: `BOOLEAN`
- **What**: Echo detected flag based on echo_score threshold.
- **Why it matters for 911**: Simple boolean for routing/quality warnings.
- **How to compute (non-ML)**: echo_detected := (echo_score >= threshold).

### Category: `mel_spectrogram`

#### `mel_band_1_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 1 (mean).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_1_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 1 (std).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_1_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 1 (min).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_1_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 1 (max).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_2_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 2 (mean).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_2_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 2 (std).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_2_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 2 (min).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_2_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 2 (max).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_3_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 3 (mean).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_3_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 3 (std).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_3_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 3 (min).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_3_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 3 (max).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_4_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 4 (mean).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_4_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 4 (std).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_4_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 4 (min).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_4_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 4 (max).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_5_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 5 (mean).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_5_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 5 (std).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_5_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 5 (min).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_5_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 5 (max).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_6_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 6 (mean).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_6_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 6 (std).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_6_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 6 (min).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_6_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 6 (max).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_7_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 7 (mean).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_7_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 7 (std).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_7_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 7 (min).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_7_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 7 (max).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_8_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 8 (mean).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_8_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 8 (std).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_8_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 8 (min).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_band_8_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Log-mel energy in mel band 8 (max).
- **Why it matters for 911**: Coarse frequency-band energy can help detect sirens, traffic rumble, or breathing bands.
- **How to compute (non-ML)**: Project STFT power onto mel filterbank; take first 8 bands; compute stats.

#### `mel_spectrogram_db_mean`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Mean log-mel energy across all mel bands per frame (mean).
- **Why it matters for 911**: Overall spectral loudness proxy, less sensitive to narrowband artifacts than RMS.
- **How to compute (non-ML)**: Average log-mel bands per frame then compute stats over time.

#### `mel_spectrogram_db_std`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Mean log-mel energy across all mel bands per frame (std).
- **Why it matters for 911**: Overall spectral loudness proxy, less sensitive to narrowband artifacts than RMS.
- **How to compute (non-ML)**: Average log-mel bands per frame then compute stats over time.

#### `mel_spectrogram_db_min`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Mean log-mel energy across all mel bands per frame (min).
- **Why it matters for 911**: Overall spectral loudness proxy, less sensitive to narrowband artifacts than RMS.
- **How to compute (non-ML)**: Average log-mel bands per frame then compute stats over time.

#### `mel_spectrogram_db_max`

- **Type**: `FLOAT`
- **Unit**: `log-energy`
- **What**: Mean log-mel energy across all mel bands per frame (max).
- **Why it matters for 911**: Overall spectral loudness proxy, less sensitive to narrowband artifacts than RMS.
- **How to compute (non-ML)**: Average log-mel bands per frame then compute stats over time.

### Category: `mfcc`

#### `mfcc_1_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 1 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_1_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 1 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_1_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 1 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_1_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 1 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_2_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 2 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_2_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 2 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_2_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 2 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_2_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 2 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_3_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 3 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_3_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 3 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_3_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 3 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_3_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 3 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_4_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 4 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_4_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 4 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_4_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 4 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_4_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 4 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_5_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 5 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_5_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 5 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_5_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 5 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_5_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 5 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_6_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 6 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_6_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 6 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_6_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 6 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_6_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 6 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_7_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 7 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_7_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 7 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_7_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 7 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_7_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 7 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_8_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 8 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_8_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 8 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_8_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 8 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_8_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 8 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_9_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 9 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_9_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 9 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_9_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 9 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_9_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 9 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_10_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 10 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_10_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 10 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_10_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 10 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_10_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 10 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_11_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 11 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_11_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 11 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_11_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 11 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_11_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 11 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_12_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 12 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_12_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 12 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_12_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 12 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_12_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 12 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_13_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 13 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_13_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 13 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_13_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 13 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_13_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 13 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_1_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 1 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_1_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 1 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_1_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 1 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_1_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 1 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_2_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 2 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_2_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 2 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_2_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 2 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_2_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 2 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_3_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 3 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_3_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 3 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_3_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 3 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_3_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 3 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_4_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 4 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_4_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 4 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_4_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 4 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_4_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 4 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_5_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 5 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_5_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 5 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_5_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 5 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_5_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 5 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_6_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 6 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_6_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 6 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_6_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 6 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_6_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 6 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_7_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 7 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_7_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 7 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_7_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 7 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_7_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 7 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_8_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 8 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_8_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 8 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_8_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 8 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_8_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 8 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_9_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 9 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_9_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 9 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_9_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 9 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_9_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 9 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_10_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 10 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_10_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 10 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_10_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 10 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_10_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 10 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_11_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 11 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_11_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 11 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_11_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 11 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_11_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 11 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_12_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 12 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_12_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 12 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_12_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 12 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_12_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 12 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_13_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 13 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_13_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 13 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_13_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 13 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta_13_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta MFCCs approximate first derivative over time. Coefficient 13 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_1_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 1 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_1_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 1 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_1_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 1 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_1_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 1 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_2_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 2 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_2_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 2 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_2_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 2 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_2_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 2 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_3_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 3 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_3_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 3 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_3_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 3 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_3_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 3 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_4_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 4 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_4_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 4 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_4_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 4 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_4_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 4 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_5_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 5 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_5_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 5 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_5_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 5 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_5_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 5 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_6_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 6 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_6_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 6 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_6_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 6 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_6_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 6 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_7_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 7 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_7_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 7 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_7_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 7 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_7_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 7 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_8_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 8 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_8_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 8 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_8_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 8 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_8_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 8 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_9_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 9 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_9_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 9 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_9_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 9 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_9_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 9 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_10_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 10 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_10_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 10 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_10_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 10 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_10_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 10 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_11_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 11 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_11_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 11 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_11_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 11 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_11_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 11 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_12_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 12 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_12_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 12 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_12_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 12 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_12_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 12 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_13_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 13 (mean).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_13_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 13 (std).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_13_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 13 (min).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

#### `mfcc_delta2_13_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Delta-delta MFCCs approximate second derivative over time. Coefficient 13 (max).
- **Why it matters for 911**: Encodes timbre and dynamics; helpful for breathing/noise characterization without ML.
- **How to compute (non-ML)**: STFT power → mel filterbank → log → DCT; then compute stats per coefficient.

### Category: `noise`

#### `snr_db_est`

- **Type**: `FLOAT`
- **Unit**: `dB`
- **What**: Estimated SNR from median RMS of non-silent vs silent frames.
- **Why it matters for 911**: Low SNR can degrade intelligibility; helps triage when audio is hard to hear.
- **How to compute (non-ML)**: Compute RMS; noise=floor from silent frames; speech=median non-silent; SNR=20log10(speech/noise).

### Category: `onsets`

#### `onset_count`

- **Type**: `INT`
- **Unit**: `count`
- **What**: Count of detected transients from spectral flux peaks.
- **Why it matters for 911**: Useful for detecting repeated impacts, alarm pulses, or rhythmic backgrounds.
- **How to compute (non-ML)**: Compute spectral flux; pick peaks above mean+1.5*std.

#### `tempo_bpm_est`

- **Type**: `FLOAT`
- **Unit**: `BPM`
- **What**: Estimated tempo from onset-envelope autocorrelation.
- **Why it matters for 911**: May help identify rhythmic background audio (music) vs non-rhythmic speech/noise.
- **How to compute (non-ML)**: Autocorrelate onset envelope; pick lag in 40–240 BPM range.
- **Notes**: Not a robust music tempo detector; heuristic only.

### Category: `pauses`

#### `pause_count`

- **Type**: `INT`
- **Unit**: `count`
- **What**: Number of contiguous silence segments.
- **Why it matters for 911**: Frequent or long pauses can correlate with distress, confusion, or breathing patterns.
- **How to compute (non-ML)**: Threshold RMS to silence mask; count contiguous True segments.

#### `pause_frequency`

- **Type**: `FLOAT`
- **Unit**: `count/sec`
- **What**: Pause count divided by call duration.
- **Why it matters for 911**: Normalizes pause_count across recordings of different length.
- **How to compute (non-ML)**: pause_count / duration_sec.

#### `pause_duration_mean`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Mean duration of silence segments.
- **Why it matters for 911**: Agonal breathing and severe distress can create long, irregular pauses.
- **How to compute (non-ML)**: Convert silent segment lengths (frames) to seconds; compute mean.

#### `pause_duration_std`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Std-dev of silence segment durations.
- **Why it matters for 911**: Irregular pauses can indicate unstable breathing or chaotic scene dynamics.
- **How to compute (non-ML)**: Std of pause durations in seconds.

#### `pause_duration_max`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Maximum silence segment duration.
- **Why it matters for 911**: Very long pauses can indicate unconsciousness, phone away from speaker, or disconnection.
- **How to compute (non-ML)**: Max of pause durations in seconds.

### Category: `pitch`

#### `pitch_hz_mean`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Fundamental frequency (F0) estimated via autocorrelation (mean).
- **Why it matters for 911**: Pitch shifts with stress; helps separate voiced speech from noisy breathing patterns.
- **How to compute (non-ML)**: Autocorrelation peak pick within [50,400] Hz on non-silent frames; stats over voiced frames.
- **Notes**: Heuristic pitch tracker (non-ML); values can be NaN for unvoiced frames.

#### `pitch_hz_std`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Fundamental frequency (F0) estimated via autocorrelation (std).
- **Why it matters for 911**: Pitch shifts with stress; helps separate voiced speech from noisy breathing patterns.
- **How to compute (non-ML)**: Autocorrelation peak pick within [50,400] Hz on non-silent frames; stats over voiced frames.
- **Notes**: Heuristic pitch tracker (non-ML); values can be NaN for unvoiced frames.

#### `pitch_hz_min`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Fundamental frequency (F0) estimated via autocorrelation (min).
- **Why it matters for 911**: Pitch shifts with stress; helps separate voiced speech from noisy breathing patterns.
- **How to compute (non-ML)**: Autocorrelation peak pick within [50,400] Hz on non-silent frames; stats over voiced frames.
- **Notes**: Heuristic pitch tracker (non-ML); values can be NaN for unvoiced frames.

#### `pitch_hz_max`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Fundamental frequency (F0) estimated via autocorrelation (max).
- **Why it matters for 911**: Pitch shifts with stress; helps separate voiced speech from noisy breathing patterns.
- **How to compute (non-ML)**: Autocorrelation peak pick within [50,400] Hz on non-silent frames; stats over voiced frames.
- **Notes**: Heuristic pitch tracker (non-ML); values can be NaN for unvoiced frames.

#### `pitch_instability`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for pitch_hz_std.
- **Why it matters for 911**: Captures pitch volatility which can rise under stress or unstable phonation.
- **How to compute (non-ML)**: pitch_instability := pitch_hz_std.

#### `voiced_prob_mean`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Heuristic voicing confidence from normalized autocorrelation peak (mean).
- **Why it matters for 911**: Useful for debugging pitch/voicing tracking stability.
- **How to compute (non-ML)**: Normalize autocorrelation peak at detected pitch period by r0; aggregate.

#### `voiced_prob_std`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Heuristic voicing confidence from normalized autocorrelation peak (std).
- **Why it matters for 911**: Useful for debugging pitch/voicing tracking stability.
- **How to compute (non-ML)**: Normalize autocorrelation peak at detected pitch period by r0; aggregate.

#### `voiced_prob_min`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Heuristic voicing confidence from normalized autocorrelation peak (min).
- **Why it matters for 911**: Useful for debugging pitch/voicing tracking stability.
- **How to compute (non-ML)**: Normalize autocorrelation peak at detected pitch period by r0; aggregate.

#### `voiced_prob_max`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Heuristic voicing confidence from normalized autocorrelation peak (max).
- **Why it matters for 911**: Useful for debugging pitch/voicing tracking stability.
- **How to compute (non-ML)**: Normalize autocorrelation peak at detected pitch period by r0; aggregate.

#### `vibrato_frequency_hz`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Dominant low-frequency modulation rate in the pitch contour (3–10 Hz).
- **Why it matters for 911**: Can reflect tremor-like modulations in stressed speech (use cautiously).
- **How to compute (non-ML)**: Detrend pitch contour; FFT; pick peak 3–10 Hz.

#### `vibrato_depth_hz`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Amplitude proxy of vibrato modulation in pitch contour.
- **Why it matters for 911**: Larger depth can correlate with unstable phonation (not a medical diagnosis).
- **How to compute (non-ML)**: Magnitude at vibrato peak in pitch FFT (roughly scaled).

#### `fundamental_frequency`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Single scalar alias for fundamental frequency (uses pitch_hz_mean).
- **Why it matters for 911**: Compatibility with schemas expecting one F0 field.
- **How to compute (non-ML)**: fundamental_frequency := pitch_hz_mean.

#### `vibrato_frequency`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for vibrato_frequency_hz.
- **Why it matters for 911**: Compatibility alias.
- **How to compute (non-ML)**: vibrato_frequency := vibrato_frequency_hz.

#### `vibrato_depth`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Alias for vibrato_depth_hz.
- **Why it matters for 911**: Compatibility alias.
- **How to compute (non-ML)**: vibrato_depth := vibrato_depth_hz.

### Category: `prosody`

#### `speech_rhythm_regularity`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Regularity score from coefficient-of-variation of energy-peak intervals.
- **Why it matters for 911**: Irregular rhythm can reflect chaotic speech or irregular breathing/crying patterns.
- **How to compute (non-ML)**: Detect energy peaks; compute inter-peak intervals; regularity≈1/(1+CV).
- **Notes**: Heuristic; not transcript-based.

#### `speech_regularity_score`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Alias for speech_rhythm_regularity.
- **Why it matters for 911**: Compatibility with alternative schema naming.
- **How to compute (non-ML)**: speech_regularity_score := speech_rhythm_regularity.

#### `speech_rate_wpm_est`

- **Type**: `FLOAT`
- **Unit**: `words/min`
- **What**: Estimated speech rate (WPM) from energy-peak syllable proxy.
- **Why it matters for 911**: Panic often increases speaking rate; helps quantify urgency without ASR.
- **How to compute (non-ML)**: Count energy peaks as syllable proxy; convert to WPM using syllables/word≈1.4.
- **Notes**: Approximate; true WPM requires transcripts (ML ASR).

#### `speech_rate_wpm`

- **Type**: `FLOAT`
- **Unit**: `words/min`
- **What**: Alias for speech_rate_wpm_est.
- **Why it matters for 911**: Keeps compatibility with schemas that expect `speech_rate_wpm`.
- **How to compute (non-ML)**: speech_rate_wpm := speech_rate_wpm_est.

#### `speech_rate`

- **Type**: `FLOAT`
- **Unit**: `words/min`
- **What**: Alias for speech_rate_wpm_est.
- **Why it matters for 911**: Keeps compatibility with schemas that use `speech_rate`.
- **How to compute (non-ML)**: speech_rate := speech_rate_wpm_est.

### Category: `segmentation`

#### `silence_duration_ratio`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Fraction of frames below a relative RMS dB threshold (silence).
- **Why it matters for 911**: Long silences can indicate caller incapacity, dropped calls, or agonal breathing gaps.
- **How to compute (non-ML)**: Compute RMS per frame; convert to dB relative to max RMS; count frames < threshold.

#### `voice_activity_ratio`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Fraction of frames above the silence threshold (non-silent).
- **Why it matters for 911**: Rough proxy for how speech-heavy the call is (non-ML VAD heuristic).
- **How to compute (non-ML)**: 1 - silence_duration_ratio using RMS thresholding.
- **Notes**: This is a heuristic and is not a true ML VAD.

#### `speaking_duration`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Approximate total time in non-silent frames.
- **Why it matters for 911**: Helps quantify caller/room activity level; supports pause/silence analytics.
- **How to compute (non-ML)**: Count non-silent frames and multiply by hop duration.

#### `listening_duration`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Approximate time not speaking (duration_sec - speaking_duration).
- **Why it matters for 911**: Proxy for time spent listening/waiting; supports coaching/CPR cadence analysis.
- **How to compute (non-ML)**: duration_sec - speaking_duration.

#### `speech_segment_count`

- **Type**: `INT`
- **Unit**: `count`
- **What**: Number of contiguous non-silent segments (speech/activity segments).
- **Why it matters for 911**: Summarizes burstiness/turn-like structure without diarization.
- **How to compute (non-ML)**: Invert silence mask, count contiguous segments.

#### `speech_segment_duration_mean`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Mean duration of non-silent segments.
- **Why it matters for 911**: Short bursts may indicate gasps/crying; longer segments indicate sustained speech.
- **How to compute (non-ML)**: Convert segment lengths to seconds; compute mean.

#### `speech_segment_duration_std`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Std-dev of non-silent segment durations.
- **Why it matters for 911**: High variability can indicate irregular breathing or chaotic interaction.
- **How to compute (non-ML)**: Std of segment durations in seconds.

#### `speech_segment_duration_max`

- **Type**: `FLOAT`
- **Unit**: `sec`
- **What**: Max duration of non-silent segments.
- **Why it matters for 911**: Very long segments can indicate continuous background audio or extended speech.
- **How to compute (non-ML)**: Max of segment durations in seconds.

### Category: `signal_stats`

#### `dc_offset_mean`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Mean of the raw waveform samples (DC offset).
- **Why it matters for 911**: Large DC offsets can indicate capture/codec artifacts and can skew energy-based thresholds.
- **How to compute (non-ML)**: Compute mean(y) over all samples.

#### `abs_peak`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Maximum absolute amplitude in the waveform.
- **Why it matters for 911**: Detects very loud events and potential clipping; useful for gain normalization checks.
- **How to compute (non-ML)**: max(abs(y)).

#### `peak_to_peak`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Peak-to-peak amplitude (max(y)-min(y)).
- **Why it matters for 911**: Another loudness range indicator; can help spot saturated recordings.
- **How to compute (non-ML)**: max(y)-min(y).

#### `clipping_ratio`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Fraction of samples with abs(y) >= 0.99 (near clipping).
- **Why it matters for 911**: Clipping can destroy intelligibility and distort pitch/energy features.
- **How to compute (non-ML)**: mean(abs(y) >= 0.99).

#### `crest_factor`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Crest factor (abs_peak / rms_mean).
- **Why it matters for 911**: High crest factor indicates transient-heavy signals (impacts/alarms) vs steady noise.
- **How to compute (non-ML)**: abs_peak / (rms_mean + eps).

#### `dynamic_range_p95_p05`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Dynamic range proxy: 95th minus 5th percentile of abs(y).
- **Why it matters for 911**: Captures how much amplitude varies; useful for distinguishing steady noise vs bursts/yelling.
- **How to compute (non-ML)**: percentile(abs(y),95) - percentile(abs(y),5).

#### `amplitude_entropy`

- **Type**: `FLOAT`
- **Unit**: `nats`
- **What**: Shannon entropy of an amplitude histogram.
- **Why it matters for 911**: Higher entropy often indicates noise-like signals; lower can indicate more tonal/structured signals.
- **How to compute (non-ML)**: Histogram y in [-1,1], compute -sum(p log p).

#### `amplitude_skewness`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Skewness of the waveform amplitude distribution.
- **Why it matters for 911**: Can flag asymmetric clipping or DC bias; mostly a diagnostic feature.
- **How to compute (non-ML)**: Third standardized moment of y.

#### `amplitude_kurtosis_excess`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Excess kurtosis of the waveform amplitude distribution.
- **Why it matters for 911**: High kurtosis indicates heavy tails/spikes (impacts) vs smooth signals.
- **How to compute (non-ML)**: Fourth standardized moment minus 3.

### Category: `spectral`

#### `spectral_centroid_hz_mean`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Spectral centroid per frame (center of mass of magnitude spectrum). (mean).
- **Why it matters for 911**: Higher centroid often indicates harsher/brighter sounds; lower can reflect low-frequency breathing/noise.
- **How to compute (non-ML)**: Compute sum(freq*mag)/sum(mag) per frame; aggregate.

#### `spectral_centroid_hz_std`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Spectral centroid per frame (center of mass of magnitude spectrum). (std).
- **Why it matters for 911**: Higher centroid often indicates harsher/brighter sounds; lower can reflect low-frequency breathing/noise.
- **How to compute (non-ML)**: Compute sum(freq*mag)/sum(mag) per frame; aggregate.

#### `spectral_centroid_hz_min`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Spectral centroid per frame (center of mass of magnitude spectrum). (min).
- **Why it matters for 911**: Higher centroid often indicates harsher/brighter sounds; lower can reflect low-frequency breathing/noise.
- **How to compute (non-ML)**: Compute sum(freq*mag)/sum(mag) per frame; aggregate.

#### `spectral_centroid_hz_max`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Spectral centroid per frame (center of mass of magnitude spectrum). (max).
- **Why it matters for 911**: Higher centroid often indicates harsher/brighter sounds; lower can reflect low-frequency breathing/noise.
- **How to compute (non-ML)**: Compute sum(freq*mag)/sum(mag) per frame; aggregate.

#### `spectral_bandwidth_hz_mean`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Spectral bandwidth per frame (spread around centroid). (mean).
- **Why it matters for 911**: Distinguishes narrowband tones (beeps) from broadband noise (traffic).
- **How to compute (non-ML)**: Compute sqrt(sum((f-centroid)^2*mag)/sum(mag)) per frame; aggregate.

#### `spectral_bandwidth_hz_std`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Spectral bandwidth per frame (spread around centroid). (std).
- **Why it matters for 911**: Distinguishes narrowband tones (beeps) from broadband noise (traffic).
- **How to compute (non-ML)**: Compute sqrt(sum((f-centroid)^2*mag)/sum(mag)) per frame; aggregate.

#### `spectral_bandwidth_hz_min`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Spectral bandwidth per frame (spread around centroid). (min).
- **Why it matters for 911**: Distinguishes narrowband tones (beeps) from broadband noise (traffic).
- **How to compute (non-ML)**: Compute sqrt(sum((f-centroid)^2*mag)/sum(mag)) per frame; aggregate.

#### `spectral_bandwidth_hz_max`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Spectral bandwidth per frame (spread around centroid). (max).
- **Why it matters for 911**: Distinguishes narrowband tones (beeps) from broadband noise (traffic).
- **How to compute (non-ML)**: Compute sqrt(sum((f-centroid)^2*mag)/sum(mag)) per frame; aggregate.

#### `spectral_rolloff_hz_mean`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Rolloff frequency per frame (e.g., 85% cumulative power). (mean).
- **Why it matters for 911**: Captures how high-frequency energy extends; can shift with yelling, hissy noise, or compression.
- **How to compute (non-ML)**: Compute cumulative power and find frequency where it crosses 85%.

#### `spectral_rolloff_hz_std`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Rolloff frequency per frame (e.g., 85% cumulative power). (std).
- **Why it matters for 911**: Captures how high-frequency energy extends; can shift with yelling, hissy noise, or compression.
- **How to compute (non-ML)**: Compute cumulative power and find frequency where it crosses 85%.

#### `spectral_rolloff_hz_min`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Rolloff frequency per frame (e.g., 85% cumulative power). (min).
- **Why it matters for 911**: Captures how high-frequency energy extends; can shift with yelling, hissy noise, or compression.
- **How to compute (non-ML)**: Compute cumulative power and find frequency where it crosses 85%.

#### `spectral_rolloff_hz_max`

- **Type**: `FLOAT`
- **Unit**: `Hz`
- **What**: Rolloff frequency per frame (e.g., 85% cumulative power). (max).
- **Why it matters for 911**: Captures how high-frequency energy extends; can shift with yelling, hissy noise, or compression.
- **How to compute (non-ML)**: Compute cumulative power and find frequency where it crosses 85%.

#### `spectral_flatness_mean`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Spectral flatness per frame (noise-like vs tonal). (mean).
- **Why it matters for 911**: Flatness near 1 suggests broadband noise; lower suggests harmonic/tonal content.
- **How to compute (non-ML)**: Compute geometric_mean(power)/arithmetic_mean(power) per frame; aggregate.

#### `spectral_flatness_std`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Spectral flatness per frame (noise-like vs tonal). (std).
- **Why it matters for 911**: Flatness near 1 suggests broadband noise; lower suggests harmonic/tonal content.
- **How to compute (non-ML)**: Compute geometric_mean(power)/arithmetic_mean(power) per frame; aggregate.

#### `spectral_flatness_min`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Spectral flatness per frame (noise-like vs tonal). (min).
- **Why it matters for 911**: Flatness near 1 suggests broadband noise; lower suggests harmonic/tonal content.
- **How to compute (non-ML)**: Compute geometric_mean(power)/arithmetic_mean(power) per frame; aggregate.

#### `spectral_flatness_max`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Spectral flatness per frame (noise-like vs tonal). (max).
- **Why it matters for 911**: Flatness near 1 suggests broadband noise; lower suggests harmonic/tonal content.
- **How to compute (non-ML)**: Compute geometric_mean(power)/arithmetic_mean(power) per frame; aggregate.

#### `spectral_flux_mean`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Spectral flux per frame (frame-to-frame magnitude change). (mean).
- **Why it matters for 911**: Detects sudden transients (gasp onset, impact noises) and general activity level.
- **How to compute (non-ML)**: Compute L2 norm of mag[t]-mag[t-1] per frame; aggregate.

#### `spectral_flux_std`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Spectral flux per frame (frame-to-frame magnitude change). (std).
- **Why it matters for 911**: Detects sudden transients (gasp onset, impact noises) and general activity level.
- **How to compute (non-ML)**: Compute L2 norm of mag[t]-mag[t-1] per frame; aggregate.

#### `spectral_flux_min`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Spectral flux per frame (frame-to-frame magnitude change). (min).
- **Why it matters for 911**: Detects sudden transients (gasp onset, impact noises) and general activity level.
- **How to compute (non-ML)**: Compute L2 norm of mag[t]-mag[t-1] per frame; aggregate.

#### `spectral_flux_max`

- **Type**: `FLOAT`
- **Unit**: `a.u.`
- **What**: Spectral flux per frame (frame-to-frame magnitude change). (max).
- **Why it matters for 911**: Detects sudden transients (gasp onset, impact noises) and general activity level.
- **How to compute (non-ML)**: Compute L2 norm of mag[t]-mag[t-1] per frame; aggregate.

#### `spectral_entropy_mean/std/min/max`

- **Type**: `FLOAT`
- **Unit**: `nats`
- **What**: Spectral entropy stats (computed per frame, then aggregated).
- **Why it matters for 911**: Higher entropy indicates broadband/noise-like spectra; lower indicates more harmonic/tonal content.
- **How to compute (non-ML)**: Normalize power spectrum per frame; compute entropy; aggregate stats.
- **Notes**: Implemented as spectral_entropy_{stat} keys in output.

#### `spectral_crest_mean/std/min/max`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Spectral crest factor stats (max(power)/mean(power)).
- **Why it matters for 911**: High crest indicates peaky spectra (tones/sirens); lower indicates flatter spectra (noise).
- **How to compute (non-ML)**: Compute per frame; aggregate stats.
- **Notes**: Implemented as spectral_crest_{stat} keys in output.

#### `spectral_slope_mean/std/min/max`

- **Type**: `FLOAT`
- **Unit**: `log/Hz`
- **What**: Spectral slope stats from regression of log(mag) vs frequency.
- **Why it matters for 911**: Negative slope magnitude correlates with high-frequency rolloff; useful for channel/codec characterization.
- **How to compute (non-ML)**: Linear regression per frame; aggregate stats.
- **Notes**: Implemented as spectral_slope_{stat} keys in output.

#### `spectral_contrast_1..6_mean/std/min/max`

- **Type**: `FLOAT`
- **Unit**: `dB`
- **What**: Spectral contrast stats in 6 log-frequency bands.
- **Why it matters for 911**: Captures peak-vs-valley structure; can help detect siren/tones vs noise.
- **How to compute (non-ML)**: Per band, compute 95th vs 5th percentile of magnitude; convert to dB; aggregate stats.
- **Notes**: Expanded into spectral_contrast_{band}_{stat} keys.

### Category: `temporal_energy`

#### `zero_crossing_rate_mean`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Fraction of sign changes per short-time frame. (mean).
- **Why it matters for 911**: High ZCR can indicate noisy/fricative content; helps characterize noise vs voiced speech.
- **How to compute (non-ML)**: Frame signal; count sign changes per frame; aggregate.

#### `zero_crossing_rate_std`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Fraction of sign changes per short-time frame. (std).
- **Why it matters for 911**: High ZCR can indicate noisy/fricative content; helps characterize noise vs voiced speech.
- **How to compute (non-ML)**: Frame signal; count sign changes per frame; aggregate.

#### `zero_crossing_rate_min`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Fraction of sign changes per short-time frame. (min).
- **Why it matters for 911**: High ZCR can indicate noisy/fricative content; helps characterize noise vs voiced speech.
- **How to compute (non-ML)**: Frame signal; count sign changes per frame; aggregate.

#### `zero_crossing_rate_max`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Fraction of sign changes per short-time frame. (max).
- **Why it matters for 911**: High ZCR can indicate noisy/fricative content; helps characterize noise vs voiced speech.
- **How to compute (non-ML)**: Frame signal; count sign changes per frame; aggregate.

#### `rms_mean`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Short-time RMS energy per frame. (mean).
- **Why it matters for 911**: Proxy for loudness; supports VAD/pause and stress-related volatility signals.
- **How to compute (non-ML)**: Compute sqrt(mean(frame^2)) per frame; aggregate.

#### `rms_std`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Short-time RMS energy per frame. (std).
- **Why it matters for 911**: Proxy for loudness; supports VAD/pause and stress-related volatility signals.
- **How to compute (non-ML)**: Compute sqrt(mean(frame^2)) per frame; aggregate.

#### `rms_min`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Short-time RMS energy per frame. (min).
- **Why it matters for 911**: Proxy for loudness; supports VAD/pause and stress-related volatility signals.
- **How to compute (non-ML)**: Compute sqrt(mean(frame^2)) per frame; aggregate.

#### `rms_max`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Short-time RMS energy per frame. (max).
- **Why it matters for 911**: Proxy for loudness; supports VAD/pause and stress-related volatility signals.
- **How to compute (non-ML)**: Compute sqrt(mean(frame^2)) per frame; aggregate.

#### `energy_mean`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Short-time energy per frame (sum of squares). (mean).
- **Why it matters for 911**: Another loudness/effort proxy; useful for volatility and segmentation.
- **How to compute (non-ML)**: Compute sum(frame^2) per frame; aggregate.

#### `energy_std`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Short-time energy per frame (sum of squares). (std).
- **Why it matters for 911**: Another loudness/effort proxy; useful for volatility and segmentation.
- **How to compute (non-ML)**: Compute sum(frame^2) per frame; aggregate.

#### `energy_min`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Short-time energy per frame (sum of squares). (min).
- **Why it matters for 911**: Another loudness/effort proxy; useful for volatility and segmentation.
- **How to compute (non-ML)**: Compute sum(frame^2) per frame; aggregate.

#### `energy_max`

- **Type**: `FLOAT`
- **Unit**: `linear`
- **What**: Short-time energy per frame (sum of squares). (max).
- **Why it matters for 911**: Another loudness/effort proxy; useful for volatility and segmentation.
- **How to compute (non-ML)**: Compute sum(frame^2) per frame; aggregate.

#### `energy_volatility`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Energy volatility: energy_std / energy_mean.
- **Why it matters for 911**: Higher volatility often indicates bursts (gasping, crying, yelling) rather than steady signals.
- **How to compute (non-ML)**: Compute frame energies, then std/mean.

### Category: `voice_quality`

#### `hnr_db_mean`

- **Type**: `FLOAT`
- **Unit**: `dB`
- **What**: Harmonics-to-noise ratio estimated from autocorrelation (mean).
- **Why it matters for 911**: Lower HNR indicates noisier, less periodic signals (breathing, background noise).
- **How to compute (non-ML)**: From autocorrelation at pitch lag: HNR≈10log10(rp/(r0-rp)).
- **Notes**: Approximation; Praat/parselmouth yields higher-fidelity HNR.

#### `hnr_db_std`

- **Type**: `FLOAT`
- **Unit**: `dB`
- **What**: Harmonics-to-noise ratio estimated from autocorrelation (std).
- **Why it matters for 911**: Lower HNR indicates noisier, less periodic signals (breathing, background noise).
- **How to compute (non-ML)**: From autocorrelation at pitch lag: HNR≈10log10(rp/(r0-rp)).
- **Notes**: Approximation; Praat/parselmouth yields higher-fidelity HNR.

#### `hnr_db_min`

- **Type**: `FLOAT`
- **Unit**: `dB`
- **What**: Harmonics-to-noise ratio estimated from autocorrelation (min).
- **Why it matters for 911**: Lower HNR indicates noisier, less periodic signals (breathing, background noise).
- **How to compute (non-ML)**: From autocorrelation at pitch lag: HNR≈10log10(rp/(r0-rp)).
- **Notes**: Approximation; Praat/parselmouth yields higher-fidelity HNR.

#### `hnr_db_max`

- **Type**: `FLOAT`
- **Unit**: `dB`
- **What**: Harmonics-to-noise ratio estimated from autocorrelation (max).
- **Why it matters for 911**: Lower HNR indicates noisier, less periodic signals (breathing, background noise).
- **How to compute (non-ML)**: From autocorrelation at pitch lag: HNR≈10log10(rp/(r0-rp)).
- **Notes**: Approximation; Praat/parselmouth yields higher-fidelity HNR.

#### `nhr`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Noise-to-harmonics ratio derived from HNR mean (rough).
- **Why it matters for 911**: Complement of HNR; higher suggests more noise-like voicing/background.
- **How to compute (non-ML)**: nhr := 10^(-hnr_db_mean/10).

#### `jitter_local`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Local jitter proxy from frame-level pitch period variability.
- **Why it matters for 911**: Micro-variations can increase in strained/unstable phonation.
- **How to compute (non-ML)**: Mean(|Δperiod|)/mean(period) over voiced frames.
- **Notes**: Approximation; true jitter is computed per glottal cycle.

#### `shimmer_local`

- **Type**: `FLOAT`
- **Unit**: `ratio`
- **What**: Local shimmer proxy from amplitude (RMS) variability across voiced frames.
- **Why it matters for 911**: Amplitude instability may rise with trembling voice/crying.
- **How to compute (non-ML)**: Mean(|ΔRMS|)/mean(RMS) over voiced frames.
- **Notes**: Approximation; true shimmer is computed per cycle.

#### `voice_quality_roughness`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Heuristic roughness score derived from jitter+shimmer.
- **Why it matters for 911**: Provides an interpretable non-ML scalar for unstable voice quality.
- **How to compute (non-ML)**: Normalize(jitter_local + shimmer_local) into 0..1 with fixed bounds.
- **Notes**: Rule-based score, not ML.

#### `voice_quality_breathiness`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Heuristic breathiness score derived from NHR.
- **Why it matters for 911**: Breathy/aspirated voicing can appear in distress or respiratory issues.
- **How to compute (non-ML)**: Normalize(nhr) into 0..1 with fixed bounds.
- **Notes**: Rule-based score, not ML.

#### `voice_quality_strain`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Heuristic strain score derived from average loudness (RMS dB).
- **Why it matters for 911**: High vocal effort can correlate with shouting or panic.
- **How to compute (non-ML)**: Normalize(mean RMS dB) into 0..1 with fixed bounds.
- **Notes**: Rule-based score, not ML.

#### `voice_strain`

- **Type**: `FLOAT`
- **Unit**: `0..1`
- **What**: Alias for voice_quality_strain.
- **Why it matters for 911**: Keeps compatibility with common schema naming.
- **How to compute (non-ML)**: voice_strain := voice_quality_strain.

#### `formant_frequencies_hz`

- **Type**: `ARRAY<FLOAT?>`
- **Unit**: `Hz`
- **What**: Estimated [F1, F2, F3] median formant frequencies from LPC (approx).
- **Why it matters for 911**: Can help characterize vocal tract resonances; may help separate speech vs certain noises.
- **How to compute (non-ML)**: Run LPC (Levinson-Durbin) on voiced frames; find formant peaks from polynomial roots.
- **Notes**: Approximate; telephony bandwidth limits accuracy.

#### `formant_frequencies`

- **Type**: `ARRAY<FLOAT?>`
- **Unit**: `Hz`
- **What**: Alias for formant_frequencies_hz.
- **Why it matters for 911**: Compatibility alias.
- **How to compute (non-ML)**: formant_frequencies := formant_frequencies_hz.

### ML-only fields to defer (not computed)

#### `speaker_id / speaker_type / (high-quality) speaker_segments_*`

- **Why**: Needed for interruption/overlap metrics and caller-vs-dispatcher separation.
- **Reason**: High-quality diarization typically requires ML (or separate channels). This repo also provides a lightweight non-ML baseline (`diarization_*` fields) for approximate speaker turns.

#### `interruption_count / overlap_duration`

- **Why**: Operational coaching and conversation dynamics analytics.
- **Reason**: Requires diarization (ML) for mono; possible from true dual-channel audio without ML.

#### `keywords / true speech_rate_wpm from words`

- **Why**: Routing and intent classification; accurate speech rate.
- **Reason**: Requires ASR (ML) to transcribe speech.

#### `emotion_label / stress_indicator_score / deception_likelihood`

- **Why**: High-level alerting and triage.
- **Reason**: Requires emotion/stress/deception ML models; DSP heuristics can be proxies but not ground-truth labels.

#### `alert_type / recommend_action (CARDIAC_ARREST, CPR_RECOMMENDED, etc.)`

- **Why**: Dispatch automation and decision support.
- **Reason**: Requires NLP/ML + business rules; not derivable from DSP alone with high reliability.

