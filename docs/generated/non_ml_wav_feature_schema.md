<!--
AUTO-GENERATED FILE. DO NOT EDIT BY HAND.
Source of truth: voice_audio/spec/feature_spec.py
Regenerate: python3 -m voice_audio.spec.generate_docs
-->

## Non-ML WAV Feature Schema

This schema matches the JSONL output of `python3 -m voice_audio.cli.extract`.

| name | type | unit | category | description |
|---|---:|---:|---|---|
| `path` | `STRING` | `` | `core` | Filesystem path of the WAV analyzed. |
| `sample_rate` | `INT` | `Hz` | `core` | Samples per second from the WAV header. |
| `channels` | `INT` | `` | `core` | Number of audio channels (1=mono, 2=stereo). |
| `bit_rate` | `INT` | `bits/sec` | `core` | Bitrate for PCM WAV: sample_rate * channels * bits_per_sample. |
| `duration_sec` | `FLOAT` | `sec` | `core` | Audio duration in seconds. |
| `num_samples` | `INT` | `samples` | `core` | Number of mono samples analyzed (after downmix if stereo). |
| `audio_bytes_base64` | `STRING` | `` | `core` | Base64-encoded WAV bytes (optional; large). |
| `psap_location` | `STRING` | `` | `core` | PSAP/call-center location tag (metadata, not from audio). |
| `zero_crossing_rate_mean` | `FLOAT` | `ratio` | `temporal_energy` | Fraction of sign changes per short-time frame. (mean). |
| `zero_crossing_rate_std` | `FLOAT` | `ratio` | `temporal_energy` | Fraction of sign changes per short-time frame. (std). |
| `zero_crossing_rate_min` | `FLOAT` | `ratio` | `temporal_energy` | Fraction of sign changes per short-time frame. (min). |
| `zero_crossing_rate_max` | `FLOAT` | `ratio` | `temporal_energy` | Fraction of sign changes per short-time frame. (max). |
| `rms_mean` | `FLOAT` | `linear` | `temporal_energy` | Short-time RMS energy per frame. (mean). |
| `rms_std` | `FLOAT` | `linear` | `temporal_energy` | Short-time RMS energy per frame. (std). |
| `rms_min` | `FLOAT` | `linear` | `temporal_energy` | Short-time RMS energy per frame. (min). |
| `rms_max` | `FLOAT` | `linear` | `temporal_energy` | Short-time RMS energy per frame. (max). |
| `energy_mean` | `FLOAT` | `linear` | `temporal_energy` | Short-time energy per frame (sum of squares). (mean). |
| `energy_std` | `FLOAT` | `linear` | `temporal_energy` | Short-time energy per frame (sum of squares). (std). |
| `energy_min` | `FLOAT` | `linear` | `temporal_energy` | Short-time energy per frame (sum of squares). (min). |
| `energy_max` | `FLOAT` | `linear` | `temporal_energy` | Short-time energy per frame (sum of squares). (max). |
| `silence_duration_ratio` | `FLOAT` | `ratio` | `segmentation` | Fraction of frames below a relative RMS dB threshold (silence). |
| `voice_activity_ratio` | `FLOAT` | `ratio` | `segmentation` | Fraction of frames above the silence threshold (non-silent). |
| `diarization_enabled` | `BOOL` | `` | `diarization` | Whether lightweight diarization was computed for this row. |
| `diarization_num_speakers_est` | `INT` | `count` | `diarization` | Estimated number of speakers (clusters) in the recording. |
| `diarization_speaker_ids` | `ARRAY[STRING]` | `` | `diarization` | Anonymous speaker IDs for this call (e.g., SPEAKER_0..). |
| `diarization_speaker_durations_sec` | `ARRAY[FLOAT]` | `sec` | `diarization` | Total per-speaker speaking time (seconds) aligned to diarization_speaker_ids. |
| `diarization_speaker_time_ratio` | `ARRAY[FLOAT]` | `ratio` | `diarization` | Per-speaker speaking time ratio vs total call duration (seconds/seconds). |
| `diarization_segments` | `ARRAY[OBJECT]` | `` | `diarization` | Speaker segment list with speaker_id, start_sec, end_sec, duration_sec. |
| `diarization_speaker_trajectory` | `ARRAY[INT\|NULL]` | `` | `diarization` | Downsampled speaker index over time (aligned to trajectory_hz); null when non-speech. |
| `speaking_duration` | `FLOAT` | `sec` | `segmentation` | Approximate total time in non-silent frames. |
| `listening_duration` | `FLOAT` | `sec` | `segmentation` | Approximate time not speaking (duration_sec - speaking_duration). |
| `pause_count` | `INT` | `count` | `pauses` | Number of contiguous silence segments. |
| `pause_frequency` | `FLOAT` | `count/sec` | `pauses` | Pause count divided by call duration. |
| `pause_duration_mean` | `FLOAT` | `sec` | `pauses` | Mean duration of silence segments. |
| `pause_duration_std` | `FLOAT` | `sec` | `pauses` | Std-dev of silence segment durations. |
| `pause_duration_max` | `FLOAT` | `sec` | `pauses` | Maximum silence segment duration. |
| `spectral_centroid_hz_mean` | `FLOAT` | `Hz` | `spectral` | Spectral centroid per frame (center of mass of magnitude spectrum). (mean). |
| `spectral_centroid_hz_std` | `FLOAT` | `Hz` | `spectral` | Spectral centroid per frame (center of mass of magnitude spectrum). (std). |
| `spectral_centroid_hz_min` | `FLOAT` | `Hz` | `spectral` | Spectral centroid per frame (center of mass of magnitude spectrum). (min). |
| `spectral_centroid_hz_max` | `FLOAT` | `Hz` | `spectral` | Spectral centroid per frame (center of mass of magnitude spectrum). (max). |
| `spectral_bandwidth_hz_mean` | `FLOAT` | `Hz` | `spectral` | Spectral bandwidth per frame (spread around centroid). (mean). |
| `spectral_bandwidth_hz_std` | `FLOAT` | `Hz` | `spectral` | Spectral bandwidth per frame (spread around centroid). (std). |
| `spectral_bandwidth_hz_min` | `FLOAT` | `Hz` | `spectral` | Spectral bandwidth per frame (spread around centroid). (min). |
| `spectral_bandwidth_hz_max` | `FLOAT` | `Hz` | `spectral` | Spectral bandwidth per frame (spread around centroid). (max). |
| `spectral_rolloff_hz_mean` | `FLOAT` | `Hz` | `spectral` | Rolloff frequency per frame (e.g., 85% cumulative power). (mean). |
| `spectral_rolloff_hz_std` | `FLOAT` | `Hz` | `spectral` | Rolloff frequency per frame (e.g., 85% cumulative power). (std). |
| `spectral_rolloff_hz_min` | `FLOAT` | `Hz` | `spectral` | Rolloff frequency per frame (e.g., 85% cumulative power). (min). |
| `spectral_rolloff_hz_max` | `FLOAT` | `Hz` | `spectral` | Rolloff frequency per frame (e.g., 85% cumulative power). (max). |
| `spectral_flatness_mean` | `FLOAT` | `ratio` | `spectral` | Spectral flatness per frame (noise-like vs tonal). (mean). |
| `spectral_flatness_std` | `FLOAT` | `ratio` | `spectral` | Spectral flatness per frame (noise-like vs tonal). (std). |
| `spectral_flatness_min` | `FLOAT` | `ratio` | `spectral` | Spectral flatness per frame (noise-like vs tonal). (min). |
| `spectral_flatness_max` | `FLOAT` | `ratio` | `spectral` | Spectral flatness per frame (noise-like vs tonal). (max). |
| `spectral_flux_mean` | `FLOAT` | `a.u.` | `spectral` | Spectral flux per frame (frame-to-frame magnitude change). (mean). |
| `spectral_flux_std` | `FLOAT` | `a.u.` | `spectral` | Spectral flux per frame (frame-to-frame magnitude change). (std). |
| `spectral_flux_min` | `FLOAT` | `a.u.` | `spectral` | Spectral flux per frame (frame-to-frame magnitude change). (min). |
| `spectral_flux_max` | `FLOAT` | `a.u.` | `spectral` | Spectral flux per frame (frame-to-frame magnitude change). (max). |
| `mfcc_1_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 1 (mean). |
| `mfcc_1_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 1 (std). |
| `mfcc_1_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 1 (min). |
| `mfcc_1_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 1 (max). |
| `mfcc_2_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 2 (mean). |
| `mfcc_2_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 2 (std). |
| `mfcc_2_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 2 (min). |
| `mfcc_2_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 2 (max). |
| `mfcc_3_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 3 (mean). |
| `mfcc_3_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 3 (std). |
| `mfcc_3_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 3 (min). |
| `mfcc_3_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 3 (max). |
| `mfcc_4_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 4 (mean). |
| `mfcc_4_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 4 (std). |
| `mfcc_4_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 4 (min). |
| `mfcc_4_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 4 (max). |
| `mfcc_5_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 5 (mean). |
| `mfcc_5_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 5 (std). |
| `mfcc_5_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 5 (min). |
| `mfcc_5_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 5 (max). |
| `mfcc_6_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 6 (mean). |
| `mfcc_6_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 6 (std). |
| `mfcc_6_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 6 (min). |
| `mfcc_6_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 6 (max). |
| `mfcc_7_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 7 (mean). |
| `mfcc_7_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 7 (std). |
| `mfcc_7_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 7 (min). |
| `mfcc_7_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 7 (max). |
| `mfcc_8_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 8 (mean). |
| `mfcc_8_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 8 (std). |
| `mfcc_8_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 8 (min). |
| `mfcc_8_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 8 (max). |
| `mfcc_9_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 9 (mean). |
| `mfcc_9_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 9 (std). |
| `mfcc_9_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 9 (min). |
| `mfcc_9_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 9 (max). |
| `mfcc_10_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 10 (mean). |
| `mfcc_10_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 10 (std). |
| `mfcc_10_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 10 (min). |
| `mfcc_10_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 10 (max). |
| `mfcc_11_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 11 (mean). |
| `mfcc_11_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 11 (std). |
| `mfcc_11_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 11 (min). |
| `mfcc_11_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 11 (max). |
| `mfcc_12_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 12 (mean). |
| `mfcc_12_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 12 (std). |
| `mfcc_12_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 12 (min). |
| `mfcc_12_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 12 (max). |
| `mfcc_13_mean` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 13 (mean). |
| `mfcc_13_std` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 13 (std). |
| `mfcc_13_min` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 13 (min). |
| `mfcc_13_max` | `FLOAT` | `a.u.` | `mfcc` | MFCCs are cepstral coefficients derived from log-mel energies. Coefficient 13 (max). |
| `mfcc_delta_1_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 1 (mean). |
| `mfcc_delta_1_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 1 (std). |
| `mfcc_delta_1_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 1 (min). |
| `mfcc_delta_1_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 1 (max). |
| `mfcc_delta_2_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 2 (mean). |
| `mfcc_delta_2_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 2 (std). |
| `mfcc_delta_2_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 2 (min). |
| `mfcc_delta_2_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 2 (max). |
| `mfcc_delta_3_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 3 (mean). |
| `mfcc_delta_3_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 3 (std). |
| `mfcc_delta_3_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 3 (min). |
| `mfcc_delta_3_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 3 (max). |
| `mfcc_delta_4_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 4 (mean). |
| `mfcc_delta_4_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 4 (std). |
| `mfcc_delta_4_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 4 (min). |
| `mfcc_delta_4_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 4 (max). |
| `mfcc_delta_5_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 5 (mean). |
| `mfcc_delta_5_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 5 (std). |
| `mfcc_delta_5_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 5 (min). |
| `mfcc_delta_5_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 5 (max). |
| `mfcc_delta_6_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 6 (mean). |
| `mfcc_delta_6_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 6 (std). |
| `mfcc_delta_6_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 6 (min). |
| `mfcc_delta_6_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 6 (max). |
| `mfcc_delta_7_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 7 (mean). |
| `mfcc_delta_7_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 7 (std). |
| `mfcc_delta_7_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 7 (min). |
| `mfcc_delta_7_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 7 (max). |
| `mfcc_delta_8_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 8 (mean). |
| `mfcc_delta_8_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 8 (std). |
| `mfcc_delta_8_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 8 (min). |
| `mfcc_delta_8_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 8 (max). |
| `mfcc_delta_9_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 9 (mean). |
| `mfcc_delta_9_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 9 (std). |
| `mfcc_delta_9_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 9 (min). |
| `mfcc_delta_9_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 9 (max). |
| `mfcc_delta_10_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 10 (mean). |
| `mfcc_delta_10_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 10 (std). |
| `mfcc_delta_10_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 10 (min). |
| `mfcc_delta_10_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 10 (max). |
| `mfcc_delta_11_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 11 (mean). |
| `mfcc_delta_11_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 11 (std). |
| `mfcc_delta_11_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 11 (min). |
| `mfcc_delta_11_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 11 (max). |
| `mfcc_delta_12_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 12 (mean). |
| `mfcc_delta_12_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 12 (std). |
| `mfcc_delta_12_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 12 (min). |
| `mfcc_delta_12_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 12 (max). |
| `mfcc_delta_13_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 13 (mean). |
| `mfcc_delta_13_std` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 13 (std). |
| `mfcc_delta_13_min` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 13 (min). |
| `mfcc_delta_13_max` | `FLOAT` | `a.u.` | `mfcc` | Delta MFCCs approximate first derivative over time. Coefficient 13 (max). |
| `mfcc_delta2_1_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 1 (mean). |
| `mfcc_delta2_1_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 1 (std). |
| `mfcc_delta2_1_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 1 (min). |
| `mfcc_delta2_1_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 1 (max). |
| `mfcc_delta2_2_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 2 (mean). |
| `mfcc_delta2_2_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 2 (std). |
| `mfcc_delta2_2_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 2 (min). |
| `mfcc_delta2_2_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 2 (max). |
| `mfcc_delta2_3_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 3 (mean). |
| `mfcc_delta2_3_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 3 (std). |
| `mfcc_delta2_3_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 3 (min). |
| `mfcc_delta2_3_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 3 (max). |
| `mfcc_delta2_4_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 4 (mean). |
| `mfcc_delta2_4_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 4 (std). |
| `mfcc_delta2_4_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 4 (min). |
| `mfcc_delta2_4_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 4 (max). |
| `mfcc_delta2_5_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 5 (mean). |
| `mfcc_delta2_5_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 5 (std). |
| `mfcc_delta2_5_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 5 (min). |
| `mfcc_delta2_5_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 5 (max). |
| `mfcc_delta2_6_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 6 (mean). |
| `mfcc_delta2_6_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 6 (std). |
| `mfcc_delta2_6_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 6 (min). |
| `mfcc_delta2_6_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 6 (max). |
| `mfcc_delta2_7_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 7 (mean). |
| `mfcc_delta2_7_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 7 (std). |
| `mfcc_delta2_7_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 7 (min). |
| `mfcc_delta2_7_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 7 (max). |
| `mfcc_delta2_8_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 8 (mean). |
| `mfcc_delta2_8_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 8 (std). |
| `mfcc_delta2_8_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 8 (min). |
| `mfcc_delta2_8_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 8 (max). |
| `mfcc_delta2_9_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 9 (mean). |
| `mfcc_delta2_9_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 9 (std). |
| `mfcc_delta2_9_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 9 (min). |
| `mfcc_delta2_9_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 9 (max). |
| `mfcc_delta2_10_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 10 (mean). |
| `mfcc_delta2_10_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 10 (std). |
| `mfcc_delta2_10_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 10 (min). |
| `mfcc_delta2_10_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 10 (max). |
| `mfcc_delta2_11_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 11 (mean). |
| `mfcc_delta2_11_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 11 (std). |
| `mfcc_delta2_11_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 11 (min). |
| `mfcc_delta2_11_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 11 (max). |
| `mfcc_delta2_12_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 12 (mean). |
| `mfcc_delta2_12_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 12 (std). |
| `mfcc_delta2_12_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 12 (min). |
| `mfcc_delta2_12_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 12 (max). |
| `mfcc_delta2_13_mean` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 13 (mean). |
| `mfcc_delta2_13_std` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 13 (std). |
| `mfcc_delta2_13_min` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 13 (min). |
| `mfcc_delta2_13_max` | `FLOAT` | `a.u.` | `mfcc` | Delta-delta MFCCs approximate second derivative over time. Coefficient 13 (max). |
| `mel_band_1_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 1 (mean). |
| `mel_band_1_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 1 (std). |
| `mel_band_1_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 1 (min). |
| `mel_band_1_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 1 (max). |
| `mel_band_2_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 2 (mean). |
| `mel_band_2_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 2 (std). |
| `mel_band_2_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 2 (min). |
| `mel_band_2_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 2 (max). |
| `mel_band_3_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 3 (mean). |
| `mel_band_3_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 3 (std). |
| `mel_band_3_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 3 (min). |
| `mel_band_3_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 3 (max). |
| `mel_band_4_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 4 (mean). |
| `mel_band_4_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 4 (std). |
| `mel_band_4_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 4 (min). |
| `mel_band_4_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 4 (max). |
| `mel_band_5_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 5 (mean). |
| `mel_band_5_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 5 (std). |
| `mel_band_5_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 5 (min). |
| `mel_band_5_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 5 (max). |
| `mel_band_6_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 6 (mean). |
| `mel_band_6_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 6 (std). |
| `mel_band_6_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 6 (min). |
| `mel_band_6_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 6 (max). |
| `mel_band_7_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 7 (mean). |
| `mel_band_7_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 7 (std). |
| `mel_band_7_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 7 (min). |
| `mel_band_7_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 7 (max). |
| `mel_band_8_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 8 (mean). |
| `mel_band_8_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 8 (std). |
| `mel_band_8_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 8 (min). |
| `mel_band_8_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Log-mel energy in mel band 8 (max). |
| `mel_spectrogram_db_mean` | `FLOAT` | `log-energy` | `mel_spectrogram` | Mean log-mel energy across all mel bands per frame (mean). |
| `mel_spectrogram_db_std` | `FLOAT` | `log-energy` | `mel_spectrogram` | Mean log-mel energy across all mel bands per frame (std). |
| `mel_spectrogram_db_min` | `FLOAT` | `log-energy` | `mel_spectrogram` | Mean log-mel energy across all mel bands per frame (min). |
| `mel_spectrogram_db_max` | `FLOAT` | `log-energy` | `mel_spectrogram` | Mean log-mel energy across all mel bands per frame (max). |
| `pitch_hz_mean` | `FLOAT` | `Hz` | `pitch` | Fundamental frequency (F0) estimated via autocorrelation (mean). |
| `pitch_hz_std` | `FLOAT` | `Hz` | `pitch` | Fundamental frequency (F0) estimated via autocorrelation (std). |
| `pitch_hz_min` | `FLOAT` | `Hz` | `pitch` | Fundamental frequency (F0) estimated via autocorrelation (min). |
| `pitch_hz_max` | `FLOAT` | `Hz` | `pitch` | Fundamental frequency (F0) estimated via autocorrelation (max). |
| `pitch_instability` | `FLOAT` | `Hz` | `pitch` | Alias for pitch_hz_std. |
| `voiced_prob_mean` | `FLOAT` | `0..1` | `pitch` | Heuristic voicing confidence from normalized autocorrelation peak (mean). |
| `voiced_prob_std` | `FLOAT` | `0..1` | `pitch` | Heuristic voicing confidence from normalized autocorrelation peak (std). |
| `voiced_prob_min` | `FLOAT` | `0..1` | `pitch` | Heuristic voicing confidence from normalized autocorrelation peak (min). |
| `voiced_prob_max` | `FLOAT` | `0..1` | `pitch` | Heuristic voicing confidence from normalized autocorrelation peak (max). |
| `vibrato_frequency_hz` | `FLOAT` | `Hz` | `pitch` | Dominant low-frequency modulation rate in the pitch contour (3–10 Hz). |
| `vibrato_depth_hz` | `FLOAT` | `Hz` | `pitch` | Amplitude proxy of vibrato modulation in pitch contour. |
| `hnr_db_mean` | `FLOAT` | `dB` | `voice_quality` | Harmonics-to-noise ratio estimated from autocorrelation (mean). |
| `hnr_db_std` | `FLOAT` | `dB` | `voice_quality` | Harmonics-to-noise ratio estimated from autocorrelation (std). |
| `hnr_db_min` | `FLOAT` | `dB` | `voice_quality` | Harmonics-to-noise ratio estimated from autocorrelation (min). |
| `hnr_db_max` | `FLOAT` | `dB` | `voice_quality` | Harmonics-to-noise ratio estimated from autocorrelation (max). |
| `nhr` | `FLOAT` | `ratio` | `voice_quality` | Noise-to-harmonics ratio derived from HNR mean (rough). |
| `jitter_local` | `FLOAT` | `ratio` | `voice_quality` | Local jitter proxy from frame-level pitch period variability. |
| `shimmer_local` | `FLOAT` | `ratio` | `voice_quality` | Local shimmer proxy from amplitude (RMS) variability across voiced frames. |
| `voice_quality_roughness` | `FLOAT` | `0..1` | `voice_quality` | Heuristic roughness score derived from jitter+shimmer. |
| `voice_quality_breathiness` | `FLOAT` | `0..1` | `voice_quality` | Heuristic breathiness score derived from NHR. |
| `voice_quality_strain` | `FLOAT` | `0..1` | `voice_quality` | Heuristic strain score derived from average loudness (RMS dB). |
| `voice_strain` | `FLOAT` | `0..1` | `voice_quality` | Alias for voice_quality_strain. |
| `speech_rhythm_regularity` | `FLOAT` | `0..1` | `prosody` | Regularity score from coefficient-of-variation of energy-peak intervals. |
| `speech_regularity_score` | `FLOAT` | `0..1` | `prosody` | Alias for speech_rhythm_regularity. |
| `speech_rate_wpm_est` | `FLOAT` | `words/min` | `prosody` | Estimated speech rate (WPM) from energy-peak syllable proxy. |
| `speech_rate_wpm` | `FLOAT` | `words/min` | `prosody` | Alias for speech_rate_wpm_est. |
| `speech_rate` | `FLOAT` | `words/min` | `prosody` | Alias for speech_rate_wpm_est. |
| `onset_count` | `INT` | `count` | `onsets` | Count of detected transients from spectral flux peaks. |
| `tempo_bpm_est` | `FLOAT` | `BPM` | `onsets` | Estimated tempo from onset-envelope autocorrelation. |
| `snr_db_est` | `FLOAT` | `dB` | `noise` | Estimated SNR from median RMS of non-silent vs silent frames. |
| `echo_score` | `FLOAT` | `0..1` | `environment` | Heuristic echo score from long-lag autocorrelation (50–200 ms). |
| `echo_detected` | `BOOLEAN` | `` | `environment` | Echo detected flag based on echo_score threshold. |
| `siren_detected` | `BOOLEAN` | `` | `background` | Rule-based siren detector flag. |
| `traffic_detected` | `BOOLEAN` | `` | `background` | Rule-based traffic/noise detector flag. |
| `music_detected` | `BOOLEAN` | `` | `background` | Rule-based music detector flag. |
| `tv_radio_detected` | `BOOLEAN` | `` | `background` | Rule-based TV/radio detector flag (subset of music-like). |
| `indoor_detected` | `BOOLEAN` | `` | `background` | Rule-based indoor indicator flag. |
| `background_sound_id` | `STRING` | `` | `background` | Coarse background label (SIREN/MUSIC/TRAFFIC_NOISE/QUIET/UNSPECIFIED). |
| `formant_frequencies_hz` | `ARRAY<FLOAT?>` | `Hz` | `voice_quality` | Estimated [F1, F2, F3] median formant frequencies from LPC (approx). |
| `formant_frequencies` | `ARRAY<FLOAT?>` | `Hz` | `voice_quality` | Alias for formant_frequencies_hz. |
| `dc_offset_mean` | `FLOAT` | `linear` | `signal_stats` | Mean of the raw waveform samples (DC offset). |
| `abs_peak` | `FLOAT` | `linear` | `signal_stats` | Maximum absolute amplitude in the waveform. |
| `peak_to_peak` | `FLOAT` | `linear` | `signal_stats` | Peak-to-peak amplitude (max(y)-min(y)). |
| `clipping_ratio` | `FLOAT` | `ratio` | `signal_stats` | Fraction of samples with abs(y) >= 0.99 (near clipping). |
| `crest_factor` | `FLOAT` | `ratio` | `signal_stats` | Crest factor (abs_peak / rms_mean). |
| `dynamic_range_p95_p05` | `FLOAT` | `linear` | `signal_stats` | Dynamic range proxy: 95th minus 5th percentile of abs(y). |
| `amplitude_entropy` | `FLOAT` | `nats` | `signal_stats` | Shannon entropy of an amplitude histogram. |
| `amplitude_skewness` | `FLOAT` | `a.u.` | `signal_stats` | Skewness of the waveform amplitude distribution. |
| `amplitude_kurtosis_excess` | `FLOAT` | `a.u.` | `signal_stats` | Excess kurtosis of the waveform amplitude distribution. |
| `speech_segment_count` | `INT` | `count` | `segmentation` | Number of contiguous non-silent segments (speech/activity segments). |
| `speech_segment_duration_mean` | `FLOAT` | `sec` | `segmentation` | Mean duration of non-silent segments. |
| `speech_segment_duration_std` | `FLOAT` | `sec` | `segmentation` | Std-dev of non-silent segment durations. |
| `speech_segment_duration_max` | `FLOAT` | `sec` | `segmentation` | Max duration of non-silent segments. |
| `spectral_entropy_mean/std/min/max` | `FLOAT` | `nats` | `spectral` | Spectral entropy stats (computed per frame, then aggregated). |
| `spectral_crest_mean/std/min/max` | `FLOAT` | `ratio` | `spectral` | Spectral crest factor stats (max(power)/mean(power)). |
| `spectral_slope_mean/std/min/max` | `FLOAT` | `log/Hz` | `spectral` | Spectral slope stats from regression of log(mag) vs frequency. |
| `spectral_contrast_1..6_mean/std/min/max` | `FLOAT` | `dB` | `spectral` | Spectral contrast stats in 6 log-frequency bands. |
| `energy_volatility` | `FLOAT` | `ratio` | `temporal_energy` | Energy volatility: energy_std / energy_mean. |
| `fundamental_frequency` | `FLOAT` | `Hz` | `pitch` | Single scalar alias for fundamental frequency (uses pitch_hz_mean). |
| `vibrato_frequency` | `FLOAT` | `Hz` | `pitch` | Alias for vibrato_frequency_hz. |
| `vibrato_depth` | `FLOAT` | `Hz` | `pitch` | Alias for vibrato_depth_hz. |
| `spectral_centroid_mean` | `FLOAT` | `Hz` | `compat` | Alias for spectral_centroid_hz_mean. |
| `spectral_centroid_std` | `FLOAT` | `Hz` | `compat` | Alias for spectral_centroid_hz_std. |
| `spectral_rolloff_mean` | `FLOAT` | `Hz` | `compat` | Alias for spectral_rolloff_hz_mean. |
| `spectral_rolloff_std` | `FLOAT` | `Hz` | `compat` | Alias for spectral_rolloff_hz_std. |
| `bandwidth` | `FLOAT` | `Hz` | `compat` | Alias for spectral_bandwidth_hz_mean. |
| `flux` | `FLOAT` | `a.u.` | `compat` | Alias for spectral_flux_mean. |
| `flatness` | `FLOAT` | `ratio` | `compat` | Alias for spectral_flatness_mean. |
| `mfcc_mean` | `ARRAY<FLOAT?>` | `a.u.` | `compat` | Vector of MFCC means [1..n_mfcc]. |
| `mfcc_std` | `ARRAY<FLOAT?>` | `a.u.` | `compat` | Vector of MFCC std-dev [1..n_mfcc]. |
| `pitch_mean` | `FLOAT` | `Hz` | `compat` | Alias for pitch_hz_mean. |
| `pitch_std` | `FLOAT` | `Hz` | `compat` | Alias for pitch_hz_std. |
| `pitch_vibrato_freq` | `FLOAT` | `Hz` | `compat` | Alias for vibrato_frequency_hz. |
| `tempo` | `FLOAT` | `BPM` | `compat` | Alias for tempo_bpm_est. |
| `hnr` | `FLOAT` | `dB` | `compat` | Alias for hnr_db_mean. |

### ML-only (explicitly not computed)

| name | requires_ml |
|---|---:|
| `speaker_id / speaker_type / (high-quality) speaker_segments_*` | `true` |
| `interruption_count / overlap_duration` | `true` |
| `keywords / true speech_rate_wpm from words` | `true` |
| `emotion_label / stress_indicator_score / deception_likelihood` | `true` |
| `alert_type / recommend_action (CARDIAC_ARREST, CPR_RECOMMENDED, etc.)` | `true` |
