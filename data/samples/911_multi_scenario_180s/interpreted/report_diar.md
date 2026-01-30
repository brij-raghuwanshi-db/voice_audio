## Interpreted detections (rule-based, non-ML)
This report is generated from extracted DSP features. It is **not** a medical or incident-diagnosis system.
### Siren detected (emergency vehicle audio present)
- **severity**: `critical`
- **key**: `background.siren`
- **interpretation**: A siren-like tonal modulation is present for a meaningful portion of the call.
- **evidence**:
  - **background_sound_id**: `SIREN`
  - **siren_detected**: `True`

### Vocal stress / emotion (acoustic proxy; not a classifier)
- **severity**: `warning`
- **key**: `affect.stress_emotion`
- **interpretation**: Heuristic stress/emotion estimate derived from speaking rate, rhythm regularity, pitch variability, and voice-quality proxies. Use it as a weak signal for prioritization and UI hints, not as ground truth.
- **evidence**:
  - **stress_score_0_1**: `0.725`
  - **stress_label**: `high stress / urgency (acoustic proxy)`
  - **emotion_scores_0_1**: `{'panic_stress': 0.725, 'anxiety_moderate': 0.58, 'calm_composed': 0.275, 'confusion_disorientation': 0.417, 'anger_aggression': 0.353, 'fear': 0.607, 'sadness_crying': 0.6}`
  - **reasons**: `['Fast speaking-rate estimate (≈187.4 WPM).', 'Very low rhythm regularity (≈0.250).', 'High pitch variability (CV≈0.50), often seen with stress/multi-speaker mixtures.', 'Low harmonicity/noisy voicing proxy (HNR≈2.22 dB).', 'High energy volatility (≈1.24), consistent with bursts/impacts/raised voice.']`

### Intelligibility / masking risk (siren + overlapping events)
- **severity**: `warning`
- **key**: `quality.intelligibility_risk`
- **interpretation**: Siren-like tonal energy plus irregular/overlapping activity can mask speech and reduce ASR/diarization quality. Consider noise-robust transcription and speaker separation if you need accurate content.
- **evidence**:
  - **masking_risk_0_1**: `0.726`
  - **background_sound_id**: `SIREN`
  - **siren_detected**: `True`
  - **speech_regularity_score**: `0.2498810947927038`
  - **spectral_centroid_hz_mean**: `955.9859008789062`
  - **spectral_flux_mean**: `5.0998687744140625`
  - **speech_rate_wpm_est**: `187.38095238095238`

### Urgency / triage (routing recommendation; non-medical)
- **severity**: `warning`
- **key**: `triage.urgency`
- **interpretation**: A conservative routing recommendation inferred from acoustic cues (e.g., siren, high activity, irregularity, transients). This is not a diagnosis—use it to prioritize human attention.
- **evidence**:
  - **urgency_score_0_100**: `69`
  - **urgency_level**: `high`
  - **reasons**: `['Siren detected (emergency response context).', 'High activity (voice_activity_ratio=0.735).', 'Very irregular cadence (speech_regularity_score=0.250).', 'High transient/onset rate (~3.98/sec) suggests repeated impacts/events.']`
  - **recommended_actions**: `['Escalate to human review promptly.', 'Check for background masking (siren) and consider enhanced transcription/diarization.']`

### Impulsive/transient events likely present (cannot name them)
- **severity**: `notice`
- **key**: `background.transient_events`
- **interpretation**: The feature profile strongly suggests **many impulsive events** (impacts/steps/clacks). Audio-only DSP cannot reliably label these as 'gunshots' vs 'glass break' vs 'footsteps' without a dedicated event model.
- **evidence**:
  - **transient_event_likelihood_0_1**: `0.638`
  - **crest_factor**: `11.518544560735656`
  - **onsets_per_sec_est**: `3.9833333333333334`
  - **zero_crossing_rate_mean**: `0.15422631800174713`

### Diarization (who spoke when) summary (lightweight, non-ML)
- **severity**: `notice`
- **key**: `diarization.summary`
- **interpretation**: Speaker turns were estimated by clustering MFCCs over non-silent frames (k-means) and smoothing. Use this for approximate speaker-turn structure and attribution, not identity.
- **evidence**:
  - **diarization_num_speakers_est**: `4`
  - **diarization_speaker_ids**: `['SPEAKER_0', 'SPEAKER_1', 'SPEAKER_2', 'SPEAKER_3']`
  - **diarization_speaker_durations_sec**: `[94.48, 32.74, 5.0600000000000005, 0.0]`
  - **diarization_speaker_time_ratio**: `[0.524888888888889, 0.1818888888888889, 0.028111111111111114, 0.0]`
  - **diarization_segment_count**: `121`

### Turn-taking structure (from diarization segments)
- **severity**: `notice`
- **key**: `diarization.turn_taking`
- **interpretation**: Frequent short turns suggest interruptions/rapid back-and-forth. Longer max turns suggest extended monologues (e.g., dispatcher instructions or caller narrative).
- **evidence**:
  - **total_turns**: `121`
  - **per_speaker**: `{'SPEAKER_1': {'turn_count': 63, 'turn_duration_sum_sec': 32.740000000000094, 'turn_duration_mean_sec': 0.5196825396825412, 'turn_duration_max_sec': 10.81}, 'SPEAKER_0': {'turn_count': 57, 'turn_duration_sum_sec': 94.47999999999999, 'turn_duration_mean_sec': 1.6575438596491225, 'turn_duration_max_sec': 55.17999999999999}, 'SPEAKER_2': {'turn_count': 1, 'turn_duration_sum_sec': 5.060000000000002, 'turn_duration_mean_sec': 5.060000000000002, 'turn_duration_max_sec': 5.060000000000002}}`

### Likely multiple speakers / overlapping sources (heuristic)
- **severity**: `notice`
- **key**: `scene.multi_speaker_likelihood`
- **interpretation**: Wide pitch range + high pitch variability + frequent short segments often indicates multiple speakers (dispatcher + caller + bystander) and/or overlapping foreground/background periodic sounds (e.g., siren).
- **evidence**:
  - **multi_speaker_likelihood_0_1**: `1.0`
  - **pitch_hz_min**: `52.980133056640625`
  - **pitch_hz_max**: `400.0`
  - **pitch_hz_mean**: `228.15516662597656`
  - **pitch_hz_std**: `114.99568176269531`
  - **speech_segment_count**: `103.0`
  - **duration_sec**: `180.0`

### High overall activity / many voice-active frames
- **severity**: `notice`
- **key**: `timing.activity`
- **interpretation**: The audio is active for a large fraction of time (speech + events + noise). Many short segments and pauses suggest turn-taking, interruptions, and event bursts.
- **evidence**:
  - **voice_activity_ratio**: `0.7349297183176843`
  - **speaking_duration**: `132.28`
  - **listening_duration**: `47.72`
  - **pause_count**: `104.0`
  - **pause_duration_mean**: `0.4587499797344208`
  - **pause_duration_max**: `20.799999237060547`
  - **speech_segment_count**: `103.0`
  - **speech_segment_duration_mean**: `1.2842718362808228`

### Rhythm / onsets indicate repeated transients and irregular conversational cadence
- **severity**: `notice`
- **key**: `timing.rhythm`
- **interpretation**: High onset activity suggests repeated impacts/transients (e.g., CPR compressions, running footsteps, clacks). Low regularity suggests non-uniform spacing (overlaps, bursts, and mixed events).
- **evidence**:
  - **onset_count**: `717.0`
  - **onsets_per_sec_est**: `3.9833333333333334`
  - **tempo_bpm_est**: `68.96551724137932`
  - **speech_regularity_score**: `0.2498810947927038`

### Voice-quality-like metrics indicate aperiodic/noisy segments (heuristic)
- **severity**: `notice`
- **key**: `voice_quality.summary`
- **interpretation**: These values suggest a lot of aperiodic content (noise, siren, transients) mixed with speech. In this repo they are computed from frame-level proxies, not true cycle-level Praat jitter/shimmer; treat as 'noisiness/instability indicators' rather than clinical voice pathology measures.
- **evidence**:
  - **jitter_local**: `0.1156157242263314`
  - **shimmer_local**: `0.09897202222866933`
  - **hnr_db_mean**: `2.2221992015838623`
  - **nhr**: `0.5994874280122529`

### Basic audio properties
- **severity**: `info`
- **key**: `basic.audio_properties`
- **interpretation**: Telephony-like audio (8kHz mono) suitable for call analytics and feature extraction.
- **evidence**:
  - **sample_rate**: `8000`
  - **duration_sec**: `180.0`
  - **channels**: `1`
  - **bit_rate**: `128000`

### Per-speaker energy/pitch proxies (from diarization + trajectories)
- **severity**: `info`
- **key**: `diarization.per_speaker_acoustic_proxies`
- **interpretation**: This breaks out loudness (energy) and pitch behavior per diarized speaker. It helps identify who is louder/more erratic, and which speaker dominates voiced frames.
- **evidence**:
  - **note**: `These are coarse proxies derived from downsampled trajectories; useful for relative comparisons, not absolute levels.`
  - **per_speaker**: `{'SPEAKER_0': {'trajectory_frames': 943, 'energy_proxy': {'mean': 0.1319344937801361, 'std': 0.06425514817237854, 'min': 0.0036606076173484325, 'max': 0.35857704281806946}, 'pitch_proxy': {'mean': 205.431640625, 'std': 100.47682189941406, 'min': 52.980133056640625, 'max': 400.0}, 'voiced_ratio_proxy': 0.9395546129374337}, 'SPEAKER_1': {'trajectory_frames': 334, 'energy_proxy': {'mean': 0.09309335798025131, 'std': 0.06331043690443039, 'min': 0.003648885525763035, 'max': 0.2665906250476837}, 'pitch_proxy': {'mean': 278.7631530761719, 'std': 131.0613555908203, 'min': 61.068702697753906, 'max': 400.0}, 'voiced_ratio_proxy': 0.874251497005988}, 'SPEAKER_2': {'trajectory_frames': 51, 'energy_proxy': {'mean': 0.10807070881128311, 'std': 0.04517582058906555, 'min': 0.038034837692976, 'max': 0.19391407072544098}, 'pitch_proxy': {'mean': 328.6949768066406, 'std': 46.93763732910156, 'min': 222.22222900390625, 'max': 400.0}, 'voiced_ratio_proxy': 1.0}}`

### No strong echo detected
- **severity**: `info`
- **key**: `environment.echo`
- **interpretation**: Acoustics look relatively dry; reverb is not dominant in the signal.
- **evidence**:
  - **echo_detected**: `False`
  - **echo_score**: `0.07162562023847391`

### Indoor environment not indicated
- **severity**: `info`
- **key**: `environment.indoor`
- **interpretation**: No strong evidence of indoor echo; environment may be outdoors or open space.
- **evidence**:
  - **indoor_detected**: `False`

### Capabilities & limits of feature-only interpretation
- **severity**: `info`
- **key**: `meta.capabilities_limits`
- **interpretation**: This system is **audio-only** and uses **non-ML DSP features** (no ASR/transcript). Therefore it can infer acoustic cues (stress, activity, siren, transients), but it **cannot reliably infer specific words**, exact emergency type (medical vs violence vs fire), or location names/landmarks. Many demographic attributes (gender/age/ethnicity/accent) and intent/deception are **not appropriate** to infer from these features.

### Pitch/voicing summary (heuristic; affected by siren + mixtures)
- **severity**: `info`
- **key**: `pitch.summary`
- **interpretation**: Pitch estimates show very wide variability and frequent hits at the tracker ceiling (400 Hz). In mixed audio (speech + siren + noise), this often reflects tracker saturation rather than a single speaker’s pitch. The vibrato rate aligns with low-frequency modulation that can also come from siren amplitude modulation.
- **evidence**:
  - **pitch_hz_mean**: `228.15516662597656`
  - **pitch_hz_std**: `114.99568176269531`
  - **pitch_hz_min**: `52.980133056640625`
  - **pitch_hz_max**: `400.0`
  - **pitch_cv**: `0.5040240090254546`
  - **vibrato_frequency_hz**: `3.9944444444444445`
  - **vibrato_depth_hz**: `5.689317491319445`
  - **pitch_tracker_fmax_hit_ratio_est**: `0.09388888888888888`

### Signal health / recording quality
- **severity**: `info`
- **key**: `quality.signal_health`
- **interpretation**: Low clipping and small DC offset; high crest factor implies sharp transients (impacts/CPR/footsteps/sudden noises).
- **evidence**:
  - **clipping_ratio**: `4.861111111111111e-06`
  - **dc_offset_mean**: `0.0019024554640054703`
  - **abs_peak**: `0.999969482421875`
  - **snr_db_est**: `62.86968082201397`
  - **crest_factor**: `11.518544560735656`

### Medical/violence/fire/location keywords: not inferable from these features alone
- **severity**: `info`
- **key**: `semantics.keywords_requires_asr`
- **interpretation**: These are **linguistic/semantic** detections. The current pipeline extracts **acoustic DSP features only**, so it cannot claim those phrases were spoken. To detect these reliably you need **ASR + keyword/intent models** (and optionally diarization to attribute who said what).
- **evidence**:
  - **medical_keywords**: `['chest pain', 'not breathing', 'unconscious', 'seizure', 'blood', 'injury']`
  - **violence_keywords**: `['gun', 'weapon', 'shots fired', 'stabbing', 'domestic', 'violence', 'assault']`
  - **fire_keywords**: `['smoke', 'fire', 'flames', 'burning']`
  - **location_keywords**: `['trapped', "can't get out", 'inside', 'street names', 'landmarks']`
  - **severity_keywords**: `['help', 'emergency', 'hurry', 'please']`

### Spectral profile (tone/noise mix, low-frequency dominance, transients)
- **severity**: `info`
- **key**: `spectral.summary`
- **interpretation**: Low rolloff and moderate centroid indicate substantial low-frequency energy (rumble) plus speech band content. Low average flatness suggests tonal components (siren/voiced speech) dominate overall, while entropy/flux indicate periods of noisier and more rapidly changing audio.
- **evidence**:
  - **spectral_centroid_hz_mean**: `955.9859008789062`
  - **spectral_rolloff_hz_mean**: `778.1491088867188`
  - **spectral_flatness_mean**: `0.03556341305375099`
  - **spectral_entropy_mean**: `2.8150980472564697`
  - **spectral_flux_mean**: `5.0998687744140625`

