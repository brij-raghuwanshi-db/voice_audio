export type HelpTabKey =
  | "welcome"
  | "how_to_use"
  | "architecture"
  | "charts"
  | "features"
  | "interpretations"
  | "limits_privacy"
  | "persistence";

export const HELP_TABS: { key: HelpTabKey; title: string }[] = [
  { key: "welcome", title: "Welcome" },
  { key: "how_to_use", title: "How to use" },
  { key: "architecture", title: "Architecture" },
  { key: "charts", title: "Charts & overlays" },
  { key: "features", title: "Features glossary" },
  { key: "interpretations", title: "Interpretations" },
  { key: "persistence", title: "Storage" },
  { key: "limits_privacy", title: "Limits & privacy" },
];

// Curated, UI-friendly guide text derived from the repo’s canonical docs:
// - docs/architecture.md
// - docs/glossary.md
// - docs/generated/non_ml_wav_feature_spec.md
export const HELP_CONTENT: Record<HelpTabKey, string> = {
  welcome: `
## voice_audio web portal

This portal helps you:

- Upload a **16-bit PCM WAV** call recording
- Run **non-ML DSP + heuristic** feature extraction
- Run **rule-based interpretation** to produce findings
- Explore timelines (waveform + trajectories + diarization) with **highlighted evidence overlays**

### Example scenario
The repo includes “911-style” synthetic samples (sirens, traffic, bursts, multiple speakers). A common workflow is:

1. Upload a call
2. Identify background conditions (**siren/traffic/echo**) and audio quality (SNR/clipping)
3. Inspect activity/pause patterns and speaker turns (diarization)
4. Review interpreter findings (triage/stress proxies, intelligibility risk)
`,

  how_to_use: `
## How to use this portal (step-by-step)

### 1) Upload
- Choose a \`.wav\` file (must be **16-bit PCM**, mono or stereo; stereo is downmixed to mono).
- Tip: try \`data/samples/911_multi_scenario_180s/audio/911_multi_scenario_180s.wav\`

### 2) Set extraction options
- **Include trajectories**: exports downsampled time series used by charts:
  - \`energy_contour_trajectory\`
  - \`pitch_contour_trajectory\`
- **Trajectory Hz**: sampling rate for those trajectories (default **10 Hz**).
- **Include baseline diarization**: exports:
  - \`diarization_segments\`
  - \`diarization_speaker_trajectory\` (if trajectories enabled)

### 3) Analyze
Press **Analyze WAV**.

What happens:
- The browser uploads your WAV to the local backend endpoint \`POST /api/analyze\`.
- The backend runs the repo code:
  - extraction: \`voice_audio/extraction/extract.py::extract_non_ml_features()\`
  - interpretation: \`voice_audio/interpretation/rules.py::interpret_features()\`

### 4) Read the results
- **Waveform**: play/pause and see time overlays
- **Trajectories**: energy + pitch over time
- **Per-speaker breakdown**: energy/pitch restricted to each diarized speaker
- **Interpretations**: severity-tagged findings with evidence payloads
`,

  architecture: `
## End-to-end architecture (local)

\`\`\`text
Browser UI (React)
  └─ POST /api/analyze (WAV upload)
      └─ FastAPI backend (Python)
          ├─ voice_audio/core/wav_io.py: read_wav_pcm16()
          ├─ voice_audio/core/dsp.py: framing, STFT, MFCC, pitch, etc.
          ├─ voice_audio/extraction/extract.py: extract_non_ml_features()
          ├─ (optional) voice_audio/diarization/baseline.py: diarize_mfcc_kmeans()
          └─ voice_audio/interpretation/rules.py: interpret_features() → findings
\`\`\`

### Data contracts
- **Feature row**: one JSON object per WAV (normally written as JSONL by the CLI)
- **Findings**: list of \`{key, severity, title, evidence, interpretation}\`

### Where the definitions come from
- Canonical module map: \`docs/architecture.md\`
- Canonical terms: \`docs/glossary.md\`
- Canonical list of feature keys: \`docs/generated/non_ml_wav_feature_spec.md\` and \`docs/generated/non_ml_wav_feature_schema.md\`
`,

  charts: `
## Charts & overlays (what they mean)

### Waveform
- The raw audio waveform (for playback and navigation).
- Overlays are **time segments** returned by the backend.

### Trajectories
Trajectories are downsampled series at **Trajectory Hz** (default 10 Hz):
- **Energy**: from \`energy_contour_trajectory\` (RMS proxy, heuristic)
- **Pitch**: from \`pitch_contour_trajectory\` (autocorrelation-based pitch tracker)

### Diarization overlays
- **Speaker segment** overlays come from \`diarization_segments\`.
- **Per-speaker charts** use \`diarization_speaker_trajectory\` aligned to the trajectories. Gaps mean “not that speaker”.

### Evidence overlays (important)
Some interpreter outputs are **global** (file-level) scores/flags. To show “where in time”, the backend computes **proxy evidence series** and highlights **peak segments**.

- **Siren evidence (proxy)**:
  - Derived from a coarse **band-power ratio** around 600–1600 Hz.
  - Displayed as a separate chart with a dashed threshold line, plus shaded regions.
- **Stress evidence (proxy peak)**:
  - Derived from a smoothed combination of **energy bursts** and **pitch instability**.
  - Only used to localize *where* the proxy peaks when the global stress finding is elevated.

These are **heuristics** (helpful for UI cues), not ground-truth labels.
`,

  features: `
## Features glossary (high-signal)

From \`docs/glossary.md\`:
- **WAV**: 16-bit PCM WAV (mono or stereo; stereo is downmixed to mono).
- **Feature row**: one JSON object representing extracted features for one WAV.
- **Trajectory**: downsampled time series exported at \`trajectory_hz\`.
- **Diarization**: “who spoke when?” segmentation + speaker labeling.
- **Finding**: interpreted item with \`{key, severity, title, evidence, interpretation}\`.

### Background (examples)
From the feature spec:
- \`siren_detected\`: rule-based siren detector flag
- \`traffic_detected\`: traffic/noise heuristic
- \`music_detected\`, \`tv_radio_detected\`
- \`background_sound_id\`: coarse tag (SIREN / MUSIC / TRAFFIC_NOISE / QUIET / UNSPECIFIED)

### Segmentation (examples)
- \`voice_activity_ratio\`: fraction of frames above the silence threshold
- \`pause_count\`, \`pause_duration_mean\`, \`speech_segment_count\`

### Quality (examples)
- \`snr_db_est\`: rough SNR estimate
- \`clipping_ratio\`: fraction of near-clipped samples
- \`echo_detected\` + \`echo_score\`
`,

  interpretations: `
## Interpretations (findings)

Findings are produced by \`voice_audio/interpretation/rules.py\` and shown as cards.

Each finding has:
- **severity**: \`critical\`, \`warning\`, \`notice\`, \`info\`
- **key**: stable identifier (e.g. \`background.siren\`)
- **evidence**: the numeric fields used
- **interpretation**: human-readable explanation

### What’s included (today)
- **Urgency / triage (routing)**: conservative score for operational routing (non-medical).
- **Capabilities & limits**: a reminder this is audio-only DSP (no transcript/ASR).
- **Background**: siren/traffic/music/media and echo/indoor heuristics.
- **Signal health**: clipping/DC offset/SNR-like cues.
- **Activity / pauses / rhythm**: voice activity, pause statistics, onsets.
- **Stress/emotion (acoustic proxy)**: heuristic summary from speaking-rate estimate, rhythm regularity, pitch variability, and voice-quality proxies.

### What is explicitly NOT inferred
The interpreter includes a finding that says semantic keywords (medical/violence/fire/location phrases) require ASR/transcript and are not inferable from DSP features alone.
`,

  persistence: `
## Storage (backend persistence)

If “Store analysis on backend” is enabled, the backend saves each analysis as JSON:

- \`webapp/backend_store/<analysis_id>/analysis.json\`

Endpoints:
- \`GET /api/analyses\` (list)
- \`GET /api/analyses/{analysis_id}\` (fetch one)

Disable persistence:
- Uncheck “Store analysis on backend” in the UI, or call \`/api/analyze?...&persist=false\`.
`,

  limits_privacy: `
## Limits & privacy

### Technical constraints
- WAV support is limited to **16-bit PCM** (mono or stereo).
- Many features are **heuristics**; thresholds may need tuning for real-world data.
- Baseline diarization is **non-ML** (MFCC + k-means) and can be noisy in overlaps/background sirens.

### Capability boundaries (from interpreter guidance)
This pipeline is **audio-only** (no transcript/ASR). It can infer acoustic cues (activity, siren-like energy, transients), but it **cannot reliably infer words** or incident type from audio features alone.

### Privacy
- The UI uploads the WAV to your **local backend** for analysis.
- The backend deletes the temporary WAV after processing.
- If persistence is enabled, it stores **analysis JSON** locally under \`webapp/backend_store/\`.
`,
};


