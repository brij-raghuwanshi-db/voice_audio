from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from ..utils.feature_nesting import flatten_feature_row_v2


Severity = Literal["info", "notice", "warning", "critical"]
UrgencyLevel = Literal["low", "moderate", "high", "immediate"]


@dataclass(frozen=True)
class Finding:
    key: str
    severity: Severity
    title: str
    evidence: dict[str, Any]
    interpretation: str


@dataclass(frozen=True)
class UrgencyAssessment:
    """
    Non-medical, rule-based triage assessment derived from acoustic features.

    This is intentionally phrased for operational routing (e.g., "escalate to human"),
    not for diagnosis.
    """

    score_0_100: int
    level: UrgencyLevel
    reasons: list[str]
    recommended_actions: list[str]


def _f(x: Any) -> float | None:
    try:
        if x is None:
            return None
        return float(x)
    except Exception:
        return None


def _b(x: Any) -> bool | None:
    if x is None:
        return None
    if isinstance(x, bool):
        return x
    if isinstance(x, str):
        if x.lower() in {"true", "1", "yes"}:
            return True
        if x.lower() in {"false", "0", "no"}:
            return False
    return None


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _urgency_from_features(row: dict[str, Any]) -> UrgencyAssessment:
    """
    Compute a conservative urgency score using only extracted features.

    Design goals:
    - Reward strong "emergency scene" signals (siren) and highly chaotic / transient-heavy audio.
    - Avoid medical claims. Output is routing guidance only.
    - Be robust to synthetic audio and tracker artifacts (e.g., pitch saturation).
    """
    reasons: list[str] = []
    actions: list[str] = []

    siren = _b(row.get("siren_detected")) is True or row.get("background_sound_id") == "SIREN"
    var = _f(row.get("voice_activity_ratio")) or 0.0
    reg = _f(row.get("speech_regularity_score"))
    onsets = _f(row.get("onset_count"))
    dur = _f(row.get("duration_sec")) or 0.0
    clip = _f(row.get("clipping_ratio"))

    # derived
    onsets_per_sec = (onsets / dur) if (onsets is not None and dur > 0) else None

    # scoring
    score = 0.0

    if siren:
        score += 35.0
        reasons.append("Siren detected (emergency response context).")

    if var >= 0.70:
        score += 12.0
        reasons.append(f"High activity (voice_activity_ratio={var:.3f}).")
    elif var >= 0.55:
        score += 6.0
        reasons.append(f"Moderate activity (voice_activity_ratio={var:.3f}).")

    if reg is not None and reg < 0.35:
        score += 12.0
        reasons.append(f"Very irregular cadence (speech_regularity_score={reg:.3f}).")
    elif reg is not None and reg < 0.55:
        score += 6.0
        reasons.append(f"Some irregular cadence (speech_regularity_score={reg:.3f}).")

    if onsets_per_sec is not None and onsets_per_sec >= 2.0:
        score += 10.0
        reasons.append(f"High transient/onset rate (~{onsets_per_sec:.2f}/sec) suggests repeated impacts/events.")
    elif onsets_per_sec is not None and onsets_per_sec >= 1.0:
        score += 5.0
        reasons.append(f"Moderate transient/onset rate (~{onsets_per_sec:.2f}/sec).")

    # If the audio is severely clipped, interpretation reliability drops; still urgent routing could apply,
    # but we flag it.
    if clip is not None and clip > 1e-3:
        score += 3.0
        reasons.append(f"Audio has notable clipping (clipping_ratio={clip:.2e}); may hinder automated analysis.")

    score_int = int(max(0, min(100, round(score))))

    if score_int >= 75:
        level: UrgencyLevel = "immediate"
        actions = [
            "Route to human operator/dispatcher immediately (do not rely on automation alone).",
            "If this is a live call: confirm exact location + callback number first.",
            "If this is post-call analytics: mark as high-priority for QA/review and protocol compliance checks.",
        ]
    elif score_int >= 55:
        level = "high"
        actions = [
            "Escalate to human review promptly.",
            "Check for background masking (siren) and consider enhanced transcription/diarization.",
        ]
    elif score_int >= 35:
        level = "moderate"
        actions = [
            "Queue for human review if available; otherwise proceed with automated workflow + spot checks.",
        ]
    else:
        level = "low"
        actions = [
            "Proceed with normal workflow; no strong acoustic emergency indicators detected.",
        ]

    return UrgencyAssessment(score_0_100=score_int, level=level, reasons=reasons, recommended_actions=actions)


def _stress_and_emotion_from_features(row: dict[str, Any]) -> tuple[float, str, dict[str, float], list[str]]:
    """
    Heuristic stress/emotion interpretation from acoustic-only features.

    Returns:
      (stress_score_0_1, stress_label, emotion_scores_0_1, reasons)
    """
    reasons: list[str] = []

    # Cues (all imperfect):
    # - higher speech rate can indicate urgency/panic (but also multi-speaker / segmentation artifacts)
    # - low regularity indicates chaos/interruptions (panic/confusion)
    # - high pitch CV suggests unstable voicing / multiple speakers
    # - low HNR / high "breathiness/roughness" in this repo suggests noisy/aperiodic content (can correlate with strain)
    # - high energy volatility suggests bursts
    speech_rate = _f(row.get("speech_rate_wpm_est"))
    reg = _f(row.get("speech_regularity_score"))
    f0_mean = _f(row.get("pitch_hz_mean"))
    f0_std = _f(row.get("pitch_hz_std"))
    hnr = _f(row.get("hnr_db_mean"))
    vol = _f(row.get("energy_volatility"))
    v_breath = _f(row.get("voice_quality_breathiness"))
    v_rough = _f(row.get("voice_quality_roughness"))
    v_strain = _f(row.get("voice_quality_strain"))
    rms_mean = _f(row.get("rms_mean"))

    stress = 0.0

    if speech_rate is not None:
        # map 110..220 wpm -> 0..1
        stress += _clamp01((speech_rate - 110.0) / 110.0) * 0.25
        if speech_rate >= 170:
            reasons.append(f"Fast speaking-rate estimate (≈{speech_rate:.1f} WPM).")
    if reg is not None:
        stress += _clamp01((0.65 - reg) / 0.65) * 0.25
        if reg < 0.35:
            reasons.append(f"Very low rhythm regularity (≈{reg:.3f}).")
    if f0_mean is not None and f0_std is not None:
        cv = f0_std / max(f0_mean, 1e-9)
        stress += _clamp01((cv - 0.15) / 0.45) * 0.15
        if cv >= 0.35:
            reasons.append(f"High pitch variability (CV≈{cv:.2f}), often seen with stress/multi-speaker mixtures.")
    if hnr is not None:
        stress += _clamp01((10.0 - hnr) / 10.0) * 0.15
        if hnr < 5.0:
            reasons.append(f"Low harmonicity/noisy voicing proxy (HNR≈{hnr:.2f} dB).")
    if vol is not None:
        stress += _clamp01((vol - 0.5) / 1.5) * 0.10
        if vol >= 1.0:
            reasons.append(f"High energy volatility (≈{vol:.2f}), consistent with bursts/impacts/raised voice.")
    if v_breath is not None:
        stress += _clamp01(v_breath) * 0.05
    if v_rough is not None:
        stress += _clamp01(v_rough) * 0.03
    if v_strain is not None:
        stress += _clamp01(v_strain) * 0.07
        if v_strain >= 0.35:
            reasons.append(f"Moderate vocal strain proxy (≈{v_strain:.2f}).")

    # Loudness cue (very weak; depends on gain)
    if rms_mean is not None:
        stress += _clamp01((rms_mean - 0.05) / 0.20) * 0.05

    stress = _clamp01(stress)

    if stress >= 0.75:
        label = "panic / extreme stress (acoustic proxy)"
    elif stress >= 0.55:
        label = "high stress / urgency (acoustic proxy)"
    elif stress >= 0.35:
        label = "moderate stress (acoustic proxy)"
    else:
        label = "low apparent stress (acoustic proxy)"

    # Emotion scores: NOT a classifier; just a structured summary.
    # We output a distribution-like set that can be used downstream, but we keep it conservative.
    # Panic correlates with high stress; confusion correlates with low regularity + many pauses; calm is inverse.
    pause_freq = _f(row.get("pause_frequency"))
    pause_mean = _f(row.get("pause_duration_mean"))
    confusion = 0.0
    if reg is not None:
        confusion += _clamp01((0.55 - reg) / 0.55) * 0.6
    if pause_freq is not None:
        confusion += _clamp01((pause_freq - 0.3) / 0.7) * 0.2
    if pause_mean is not None:
        confusion += _clamp01((pause_mean - 0.4) / 1.2) * 0.2
    confusion = _clamp01(confusion)

    emotions = {
        "panic_stress": _clamp01(stress),
        "anxiety_moderate": _clamp01(stress * 0.8),
        "calm_composed": _clamp01(1.0 - stress),
        "confusion_disorientation": confusion,
        # These are especially unreliable without lexical content:
        "anger_aggression": _clamp01((stress * 0.4) + (_clamp01(v_strain or 0.0) * 0.2)),
        "fear": _clamp01((stress * 0.7) + (_clamp01(v_breath or 0.0) * 0.1)),
        "sadness_crying": _clamp01((_clamp01(v_breath or 0.0) * 0.4) + (_clamp01(v_rough or 0.0) * 0.2)),
    }

    return stress, label, emotions, reasons


def _capability_note() -> str:
    return (
        "This system is **audio-only** and uses **non-ML DSP features** (no ASR/transcript). "
        "Therefore it can infer acoustic cues (stress, activity, siren, transients), but it **cannot reliably infer specific words**, "
        "exact emergency type (medical vs violence vs fire), or location names/landmarks. "
        "Many demographic attributes (gender/age/ethnicity/accent) and intent/deception are **not appropriate** to infer from these features."
    )


def _is_large_value(v: Any) -> bool:
    if isinstance(v, (list, tuple)):
        return len(v) > 200
    if isinstance(v, dict):
        # nested dicts can be large too (e.g., diarization segments); keep them but don't explode by default
        return len(v) > 200
    return False


def interpret_features(
    row: dict[str, Any],
    *,
    include_all_features: bool = False,
    include_large_values: bool = False,
) -> list[Finding]:
    """
    Rule-based, non-ML interpretation of an extracted feature row.
    Produces 'findings' with evidence.

    Notes:
    - This is NOT a medical diagnosis engine.
    - Many features (pitch/jitter/shimmer/hnr) are heuristic in this repo and can be biased by mixtures
      (siren + speech + noise) and pitch-tracker saturation (e.g., f0 hitting 400 Hz).
    """
    # Accept both legacy flat v1 rows and nested v2 rows.
    # The interpreter logic below is written against the legacy flat keyspace.
    if isinstance(row, dict) and row.get("schema_version") == 2:
        row = flatten_feature_row_v2(row)

    findings: list[Finding] = []

    # --- Urgency / triage (routing) ---
    urgency = _urgency_from_features(row)
    sev_map: dict[UrgencyLevel, Severity] = {
        "low": "info",
        "moderate": "notice",
        "high": "warning",
        "immediate": "critical",
    }
    findings.append(
        Finding(
            key="triage.urgency",
            severity=sev_map[urgency.level],
            title="Urgency / triage (routing recommendation; non-medical)",
            evidence={
                "urgency_score_0_100": urgency.score_0_100,
                "urgency_level": urgency.level,
                "reasons": urgency.reasons,
                "recommended_actions": urgency.recommended_actions,
            },
            interpretation=(
                "A conservative routing recommendation inferred from acoustic cues (e.g., siren, high activity, irregularity, transients). "
                "This is not a diagnosis—use it to prioritize human attention."
            ),
        )
    )

    # --- Capability / limitations ---
    findings.append(
        Finding(
            key="meta.capabilities_limits",
            severity="info",
            title="Capabilities & limits of feature-only interpretation",
            evidence={},
            interpretation=_capability_note(),
        )
    )

    # --- Diarization summary (if present) ---
    # Prefer pyannote diarization if present (ML); otherwise fall back to baseline diarization_*.
    py_enabled = _b(row.get("pyannote_diarization_enabled"))
    if py_enabled:
        diar_source = "pyannote"
        diar_enabled = True
        diar_k = len(row.get("pyannote_diarization_speaker_ids") or []) if isinstance(row.get("pyannote_diarization_speaker_ids"), list) else None
        diar_ids = row.get("pyannote_diarization_speaker_ids")
        diar_durs = row.get("pyannote_diarization_speaker_durations_sec")
        diar_ratios = row.get("pyannote_diarization_speaker_time_ratio")
        diar_segs = row.get("pyannote_diarization_segments")
        diar_traj = row.get("pyannote_diarization_speaker_trajectory")
        diar_model = row.get("pyannote_diarization_model_id")
    else:
        diar_source = "baseline"
        diar_enabled = _b(row.get("diarization_enabled"))
        diar_k = row.get("diarization_num_speakers_est")
        diar_ids = row.get("diarization_speaker_ids")
        diar_durs = row.get("diarization_speaker_durations_sec")
        diar_ratios = row.get("diarization_speaker_time_ratio")
        diar_segs = row.get("diarization_segments")
        diar_traj = row.get("diarization_speaker_trajectory")
        diar_model = None

    if diar_enabled:
        findings.append(
            Finding(
                key="diarization.summary",
                severity="notice",
                title="Diarization (who spoke when) summary",
                evidence={
                    "diarization_source": diar_source,
                    "pyannote_model_id": diar_model,
                    "diarization_num_speakers_est": diar_k,
                    "diarization_speaker_ids": diar_ids,
                    "diarization_speaker_durations_sec": diar_durs,
                    "diarization_speaker_time_ratio": diar_ratios,
                    "diarization_segment_count": len(diar_segs) if isinstance(diar_segs, list) else None,
                },
                interpretation=(
                    "Speaker turns were estimated and exported as segments. "
                    "pyannote diarization (if enabled) uses a pre-trained ML pipeline; baseline diarization uses MFCC+k-means."
                ),
            )
        )

        # Per-speaker turn-taking stats from diarization_segments
        if isinstance(diar_segs, list) and diar_segs:
            by_spk: dict[str, dict[str, float]] = {}
            for s in diar_segs:
                sid = str(s.get("speaker_id"))
                dur_s = _f(s.get("duration_sec")) or 0.0
                by_spk.setdefault(sid, {"turns": 0.0, "dur_sum": 0.0, "dur_max": 0.0})
                by_spk[sid]["turns"] += 1.0
                by_spk[sid]["dur_sum"] += dur_s
                by_spk[sid]["dur_max"] = max(by_spk[sid]["dur_max"], dur_s)
            per_spk_turns = {
                sid: {
                    "turn_count": int(v["turns"]),
                    "turn_duration_sum_sec": v["dur_sum"],
                    "turn_duration_mean_sec": (v["dur_sum"] / max(v["turns"], 1.0)),
                    "turn_duration_max_sec": v["dur_max"],
                }
                for sid, v in by_spk.items()
            }
            total_turns = sum(int(v["turn_count"]) for v in per_spk_turns.values())
            findings.append(
                Finding(
                    key="diarization.turn_taking",
                    severity="notice",
                    title="Turn-taking structure (from diarization segments)",
                    evidence={
                        "total_turns": total_turns,
                        "per_speaker": per_spk_turns,
                    },
                    interpretation=(
                        "Frequent short turns suggest interruptions/rapid back-and-forth. Longer max turns suggest extended monologues "
                        "(e.g., dispatcher instructions or caller narrative)."
                    ),
                )
            )

        # Per-speaker acoustic proxies using trajectories (if present)
        # These are coarse because trajectories are downsampled and diarization is single-label (no overlap).
        pitch_traj = row.get("pitch_contour_trajectory")
        energy_traj = row.get("energy_contour_trajectory")
        if isinstance(diar_traj, list) and isinstance(energy_traj, list) and len(diar_traj) == len(energy_traj):
            # Optional pitch
            pitch_ok = isinstance(pitch_traj, list) and len(pitch_traj) == len(diar_traj)

            # Key by a stable speaker key:
            # - baseline diarization trajectory uses int speaker index -> "SPEAKER_{idx}"
            # - pyannote trajectory uses string speaker IDs -> use them directly
            spk_energy_vals: dict[str, list[float]] = {}
            spk_pitch_vals: dict[str, list[float]] = {}
            spk_voiced_frames: dict[str, int] = {}
            spk_total_frames: dict[str, int] = {}
            for i, lab in enumerate(diar_traj):
                if lab is None:
                    continue

                # Determine speaker key for baseline vs pyannote
                if isinstance(lab, (int, float)):
                    skey = f"SPEAKER_{int(lab)}"
                elif isinstance(lab, str):
                    # baseline might serialize ints as strings; pyannote uses non-numeric IDs
                    try:
                        skey = f"SPEAKER_{int(lab)}"
                    except Exception:
                        skey = lab
                else:
                    continue

                ev = energy_traj[i]
                if isinstance(ev, (int, float)):
                    spk_energy_vals.setdefault(skey, []).append(float(ev))
                spk_total_frames[skey] = spk_total_frames.get(skey, 0) + 1
                if pitch_ok:
                    pv = pitch_traj[i]
                    if isinstance(pv, (int, float)):
                        spk_pitch_vals.setdefault(skey, []).append(float(pv))
                        spk_voiced_frames[skey] = spk_voiced_frames.get(skey, 0) + 1

            def _mean_std(xs: list[float]) -> dict[str, float] | None:
                if not xs:
                    return None
                x = np.array(xs, dtype=np.float32)
                return {"mean": float(np.mean(x)), "std": float(np.std(x)), "min": float(np.min(x)), "max": float(np.max(x))}

            import numpy as np  # local to avoid global requirement elsewhere

            per_speaker_proxy: dict[str, dict[str, object]] = {}
            for sid in sorted(spk_total_frames.keys()):
                per_speaker_proxy[sid] = {
                    "trajectory_frames": int(spk_total_frames.get(sid, 0)),
                    "energy_proxy": _mean_std(spk_energy_vals.get(sid, [])),
                    "pitch_proxy": _mean_std(spk_pitch_vals.get(sid, [])) if pitch_ok else None,
                    "voiced_ratio_proxy": (
                        float(spk_voiced_frames.get(sid, 0) / max(1, spk_total_frames.get(sid, 0))) if pitch_ok else None
                    ),
                }

            findings.append(
                Finding(
                    key="diarization.per_speaker_acoustic_proxies",
                    severity="info",
                    title="Per-speaker energy/pitch proxies (from diarization + trajectories)",
                    evidence={
                        "note": "These are coarse proxies derived from downsampled trajectories; useful for relative comparisons, not absolute levels.",
                        "per_speaker": per_speaker_proxy,
                    },
                    interpretation=(
                        "This breaks out loudness (energy) and pitch behavior per diarized speaker. "
                        "It helps identify who is louder/more erratic, and which speaker dominates voiced frames."
                    ),
                )
            )

    else:
        findings.append(
            Finding(
                key="diarization.summary",
                severity="info",
                title="Diarization not computed",
                evidence={"diarization_enabled": diar_enabled, "pyannote_diarization_enabled": py_enabled},
                interpretation="Enable diarization in extraction (--include-diarization or --include-pyannote-diarization).",
            )
        )

    # --- Basic properties ---
    sr = row.get("sample_rate")
    dur = _f(row.get("duration_sec"))
    ch = row.get("channels")
    br = row.get("bit_rate")
    findings.append(
        Finding(
            key="basic.audio_properties",
            severity="info",
            title="Basic audio properties",
            evidence={"sample_rate": sr, "duration_sec": dur, "channels": ch, "bit_rate": br},
            interpretation="Telephony-like audio (8kHz mono) suitable for call analytics and feature extraction.",
        )
    )

    # --- Background/environment detections (rule-based, from extractor) ---
    bg_id = row.get("background_sound_id")
    siren = _b(row.get("siren_detected"))
    traffic = _b(row.get("traffic_detected"))
    music = _b(row.get("music_detected"))
    tv = _b(row.get("tv_radio_detected"))
    indoor = _b(row.get("indoor_detected"))
    echo = _b(row.get("echo_detected"))
    echo_score = _f(row.get("echo_score"))

    if bg_id == "SIREN" or siren is True:
        findings.append(
            Finding(
                key="background.siren",
                severity="critical",
                title="Siren detected (emergency vehicle audio present)",
                evidence={"background_sound_id": bg_id, "siren_detected": siren},
                interpretation="A siren-like tonal modulation is present for a meaningful portion of the call.",
            )
        )
    if traffic is True:
        findings.append(
            Finding(
                key="background.traffic",
                severity="notice",
                title="Traffic noise detected",
                evidence={"traffic_detected": traffic},
                interpretation="Broadband low-frequency noise consistent with roadway environment is present.",
            )
        )
    if music is True or tv is True:
        findings.append(
            Finding(
                key="background.media",
                severity="notice",
                title="Music/TV-like background detected",
                evidence={"music_detected": music, "tv_radio_detected": tv},
                interpretation="A rhythmic/media-like background is present (may affect intelligibility).",
            )
        )
    if echo is True:
        findings.append(
            Finding(
                key="environment.echo",
                severity="warning",
                title="Echo/reverb detected",
                evidence={"echo_detected": echo, "echo_score": echo_score},
                interpretation="Room echo / speakerphone-like acoustics likely; can reduce intelligibility and distort features.",
            )
        )
    else:
        findings.append(
            Finding(
                key="environment.echo",
                severity="info",
                title="No strong echo detected",
                evidence={"echo_detected": echo, "echo_score": echo_score},
                interpretation="Acoustics look relatively dry; reverb is not dominant in the signal.",
            )
        )
    if indoor is True:
        findings.append(
            Finding(
                key="environment.indoor",
                severity="notice",
                title="Indoor acoustics suggested",
                evidence={"indoor_detected": indoor},
                interpretation="Echo + noise profile suggests an indoor environment.",
            )
        )
    elif indoor is False:
        findings.append(
            Finding(
                key="environment.indoor",
                severity="info",
                title="Indoor environment not indicated",
                evidence={"indoor_detected": indoor},
                interpretation="No strong evidence of indoor echo; environment may be outdoors or open space.",
            )
        )

    # --- Recording quality / signal health ---
    clip = _f(row.get("clipping_ratio"))
    dc = _f(row.get("dc_offset_mean"))
    abs_peak = _f(row.get("abs_peak"))
    crest = _f(row.get("crest_factor"))
    snr = _f(row.get("snr_db_est"))
    sev: Severity = "info"
    if clip is not None and clip > 1e-3:
        sev = "warning"
    findings.append(
        Finding(
            key="quality.signal_health",
            severity=sev,
            title="Signal health / recording quality",
            evidence={"clipping_ratio": clip, "dc_offset_mean": dc, "abs_peak": abs_peak, "snr_db_est": snr, "crest_factor": crest},
            interpretation="Low clipping and small DC offset; high crest factor implies sharp transients (impacts/CPR/footsteps/sudden noises).",
        )
    )

    # --- Activity, pauses, segmentation ---
    var = _f(row.get("voice_activity_ratio"))
    speaking = _f(row.get("speaking_duration"))
    listening = _f(row.get("listening_duration"))
    pause_count = _f(row.get("pause_count"))
    pause_mean = _f(row.get("pause_duration_mean"))
    pause_max = _f(row.get("pause_duration_max"))
    seg_count = _f(row.get("speech_segment_count"))
    seg_mean = _f(row.get("speech_segment_duration_mean"))

    if var is not None and var > 0.7:
        sev = "notice"
    else:
        sev = "info"
    findings.append(
        Finding(
            key="timing.activity",
            severity=sev,
            title="High overall activity / many voice-active frames",
            evidence={
                "voice_activity_ratio": var,
                "speaking_duration": speaking,
                "listening_duration": listening,
                "pause_count": pause_count,
                "pause_duration_mean": pause_mean,
                "pause_duration_max": pause_max,
                "speech_segment_count": seg_count,
                "speech_segment_duration_mean": seg_mean,
            },
            interpretation=(
                "The audio is active for a large fraction of time (speech + events + noise). "
                "Many short segments and pauses suggest turn-taking, interruptions, and event bursts."
            ),
        )
    )

    # --- Rhythm / onsets / tempo ---
    onsets = _f(row.get("onset_count"))
    tempo = _f(row.get("tempo_bpm_est"))
    if dur and onsets is not None:
        onsets_per_sec = onsets / max(dur, 1e-9)
    else:
        onsets_per_sec = None
    reg = _f(row.get("speech_regularity_score"))
    findings.append(
        Finding(
            key="timing.rhythm",
            severity="notice" if (reg is not None and reg < 0.4) else "info",
            title="Rhythm / onsets indicate repeated transients and irregular conversational cadence",
            evidence={"onset_count": onsets, "onsets_per_sec_est": onsets_per_sec, "tempo_bpm_est": tempo, "speech_regularity_score": reg},
            interpretation=(
                "High onset activity suggests repeated impacts/transients (e.g., CPR compressions, running footsteps, clacks). "
                "Low regularity suggests non-uniform spacing (overlaps, bursts, and mixed events)."
            ),
        )
    )

    # --- Stress / emotion proxies ---
    stress, stress_label, emotions, stress_reasons = _stress_and_emotion_from_features(row)
    findings.append(
        Finding(
            key="affect.stress_emotion",
            severity="warning" if stress >= 0.70 else ("notice" if stress >= 0.45 else "info"),
            title="Vocal stress / emotion (acoustic proxy; not a classifier)",
            evidence={
                "stress_score_0_1": round(stress, 3),
                "stress_label": stress_label,
                "emotion_scores_0_1": {k: round(v, 3) for k, v in emotions.items()},
                "reasons": stress_reasons,
            },
            interpretation=(
                "Heuristic stress/emotion estimate derived from speaking rate, rhythm regularity, pitch variability, and voice-quality proxies. "
                "Use it as a weak signal for prioritization and UI hints, not as ground truth."
            ),
        )
    )

    # --- Keyword / category interpretation placeholders (explicitly: needs ASR) ---
    findings.append(
        Finding(
            key="semantics.keywords_requires_asr",
            severity="info",
            title="Medical/violence/fire/location keywords: not inferable from these features alone",
            evidence={
                "medical_keywords": ["chest pain", "not breathing", "unconscious", "seizure", "blood", "injury"],
                "violence_keywords": ["gun", "weapon", "shots fired", "stabbing", "domestic", "violence", "assault"],
                "fire_keywords": ["smoke", "fire", "flames", "burning"],
                "location_keywords": ["trapped", "can't get out", "inside", "street names", "landmarks"],
                "severity_keywords": ["help", "emergency", "hurry", "please"],
            },
            interpretation=(
                "These are **linguistic/semantic** detections. The current pipeline extracts **acoustic DSP features only**, "
                "so it cannot claim those phrases were spoken. To detect these reliably you need **ASR + keyword/intent models** "
                "(and optionally diarization to attribute who said what)."
            ),
        )
    )

    # --- Background events beyond siren (conservative, non-specific) ---
    zcr = _f(row.get("zero_crossing_rate_mean"))
    crest = _f(row.get("crest_factor"))
    transients_score = 0.0
    if crest is not None:
        transients_score += _clamp01((crest - 6.0) / 10.0) * 0.55
    if onsets_per_sec is not None:
        transients_score += _clamp01((onsets_per_sec - 0.5) / 4.0) * 0.35
    if zcr is not None:
        transients_score += _clamp01((zcr - 0.08) / 0.25) * 0.10
    transients_score = _clamp01(transients_score)
    findings.append(
        Finding(
            key="background.transient_events",
            severity="notice" if transients_score >= 0.55 else "info",
            title="Impulsive/transient events likely present (cannot name them)",
            evidence={
                "transient_event_likelihood_0_1": round(transients_score, 3),
                "crest_factor": crest,
                "onsets_per_sec_est": onsets_per_sec,
                "zero_crossing_rate_mean": zcr,
            },
            interpretation=(
                "The feature profile strongly suggests **many impulsive events** (impacts/steps/clacks). "
                "Audio-only DSP cannot reliably label these as 'gunshots' vs 'glass break' vs 'footsteps' without a dedicated event model."
            ),
        )
    )

    # --- Intelligibility / masking risk ---
    # Heuristic: siren + higher centroid/flux can indicate masking; low regularity implies overlap.
    speech_rate = _f(row.get("speech_rate_wpm_est"))
    centroid = _f(row.get("spectral_centroid_hz_mean"))
    flux = _f(row.get("spectral_flux_mean"))
    mask_risk = 0.0
    if (row.get("background_sound_id") == "SIREN") or (_b(row.get("siren_detected")) is True):
        mask_risk += 0.5
    if reg is not None:
        mask_risk += _clamp01((0.6 - reg) / 0.6) * 0.3
    if flux is not None:
        mask_risk += _clamp01(flux / 20.0) * 0.2
    mask_risk = _clamp01(mask_risk)
    findings.append(
        Finding(
            key="quality.intelligibility_risk",
            severity="warning" if mask_risk >= 0.65 else ("notice" if mask_risk >= 0.40 else "info"),
            title="Intelligibility / masking risk (siren + overlapping events)",
            evidence={
                "masking_risk_0_1": round(mask_risk, 3),
                "background_sound_id": row.get("background_sound_id"),
                "siren_detected": _b(row.get("siren_detected")),
                "speech_regularity_score": reg,
                "spectral_centroid_hz_mean": centroid,
                "spectral_flux_mean": flux,
                "speech_rate_wpm_est": speech_rate,
            },
            interpretation=(
                "Siren-like tonal energy plus irregular/overlapping activity can mask speech and reduce ASR/diarization quality. "
                "Consider noise-robust transcription and speaker separation if you need accurate content."
            ),
        )
    )

    # --- Multi-speaker likelihood (heuristic) ---
    f0_min = _f(row.get("pitch_hz_min"))
    f0_max = _f(row.get("pitch_hz_max"))
    f0_std = _f(row.get("pitch_hz_std"))
    f0_mean = _f(row.get("pitch_hz_mean"))
    seg_count = _f(row.get("speech_segment_count"))
    multi_score = 0.0
    if f0_min is not None and f0_max is not None and (f0_max - f0_min) >= 250.0:
        multi_score += 0.45
    if f0_std is not None and f0_mean is not None and (f0_std / max(f0_mean, 1e-9)) >= 0.35:
        multi_score += 0.30
    if seg_count is not None and dur is not None and dur > 0 and (seg_count / dur) >= 0.4:
        multi_score += 0.25
    multi_score = _clamp01(multi_score)
    findings.append(
        Finding(
            key="scene.multi_speaker_likelihood",
            severity="notice" if multi_score >= 0.55 else "info",
            title="Likely multiple speakers / overlapping sources (heuristic)",
            evidence={
                "multi_speaker_likelihood_0_1": round(multi_score, 3),
                "pitch_hz_min": f0_min,
                "pitch_hz_max": f0_max,
                "pitch_hz_mean": f0_mean,
                "pitch_hz_std": f0_std,
                "speech_segment_count": seg_count,
                "duration_sec": dur,
            },
            interpretation=(
                "Wide pitch range + high pitch variability + frequent short segments often indicates multiple speakers "
                "(dispatcher + caller + bystander) and/or overlapping foreground/background periodic sounds (e.g., siren)."
            ),
        )
    )

    # --- Spectral: tonal vs noise, low vs high frequency ---
    centroid = _f(row.get("spectral_centroid_hz_mean"))
    rolloff = _f(row.get("spectral_rolloff_hz_mean"))
    flat = _f(row.get("spectral_flatness_mean"))
    ent = _f(row.get("spectral_entropy_mean"))
    flux = _f(row.get("spectral_flux_mean"))
    findings.append(
        Finding(
            key="spectral.summary",
            severity="info",
            title="Spectral profile (tone/noise mix, low-frequency dominance, transients)",
            evidence={
                "spectral_centroid_hz_mean": centroid,
                "spectral_rolloff_hz_mean": rolloff,
                "spectral_flatness_mean": flat,
                "spectral_entropy_mean": ent,
                "spectral_flux_mean": flux,
            },
            interpretation=(
                "Low rolloff and moderate centroid indicate substantial low-frequency energy (rumble) plus speech band content. "
                "Low average flatness suggests tonal components (siren/voiced speech) dominate overall, while entropy/flux indicate "
                "periods of noisier and more rapidly changing audio."
            ),
        )
    )

    # --- Pitch / voicing notes (with strong caveats) ---
    f0_mean = _f(row.get("pitch_hz_mean"))
    f0_std = _f(row.get("pitch_hz_std"))
    f0_min = _f(row.get("pitch_hz_min"))
    f0_max = _f(row.get("pitch_hz_max"))
    vib_f = _f(row.get("vibrato_frequency_hz"))
    vib_d = _f(row.get("vibrato_depth_hz"))
    if f0_mean and f0_std:
        f0_cv = f0_std / max(f0_mean, 1e-9)
    else:
        f0_cv = None
    # f0 saturation check: hitting fmax a lot often means "pitch tracker is locking to harmonics/noise"
    pitch_traj = row.get("pitch_contour_trajectory") or []
    n_traj = len(pitch_traj) if isinstance(pitch_traj, list) else 0
    n_400 = 0
    if isinstance(pitch_traj, list):
        for v in pitch_traj:
            try:
                if float(v) == 400.0:
                    n_400 += 1
            except Exception:
                pass
    sat_ratio = (n_400 / n_traj) if n_traj else None

    findings.append(
        Finding(
            key="pitch.summary",
            severity="warning" if (sat_ratio is not None and sat_ratio > 0.2) else "info",
            title="Pitch/voicing summary (heuristic; affected by siren + mixtures)",
            evidence={
                "pitch_hz_mean": f0_mean,
                "pitch_hz_std": f0_std,
                "pitch_hz_min": f0_min,
                "pitch_hz_max": f0_max,
                "pitch_cv": f0_cv,
                "vibrato_frequency_hz": vib_f,
                "vibrato_depth_hz": vib_d,
                "pitch_tracker_fmax_hit_ratio_est": sat_ratio,
            },
            interpretation=(
                "Pitch estimates show very wide variability and frequent hits at the tracker ceiling (400 Hz). "
                "In mixed audio (speech + siren + noise), this often reflects tracker saturation rather than a single speaker’s pitch. "
                "The vibrato rate aligns with low-frequency modulation that can also come from siren amplitude modulation."
            ),
        )
    )

    # --- Voice quality heuristics (NOT Praat; do not diagnose) ---
    jitter = _f(row.get("jitter_local"))
    shimmer = _f(row.get("shimmer_local"))
    hnr_db = _f(row.get("hnr_db_mean"))
    nhr = _f(row.get("nhr"))
    findings.append(
        Finding(
            key="voice_quality.summary",
            severity="notice",
            title="Voice-quality-like metrics indicate aperiodic/noisy segments (heuristic)",
            evidence={"jitter_local": jitter, "shimmer_local": shimmer, "hnr_db_mean": hnr_db, "nhr": nhr},
            interpretation=(
                "These values suggest a lot of aperiodic content (noise, siren, transients) mixed with speech. "
                "In this repo they are computed from frame-level proxies, not true cycle-level Praat jitter/shimmer; "
                "treat as 'noisiness/instability indicators' rather than clinical voice pathology measures."
            ),
        )
    )

    # --- Optional: include every extracted feature key/value ---
    if include_all_features:
        values: dict[str, Any] = {}
        excluded: list[str] = []
        for k in sorted(row.keys()):
            v = row.get(k)
            if (not include_large_values) and _is_large_value(v):
                excluded.append(k)
                continue
            values[k] = v
        findings.append(
            Finding(
                key="features.all_extracted",
                severity="info",
                title="All extracted features (flattened key/value dump)",
                evidence={
                    "count_total_keys": len(row),
                    "count_included": len(values),
                    "count_excluded_large": len(excluded),
                    "excluded_large_keys": excluded,
                    "values": values,
                },
                interpretation=(
                    "This section is a completeness/auditing aid. It lists the extracted feature row after normalization "
                    "(nested v2 inputs are flattened to legacy keys). Use --include-large-values to include trajectories/large arrays."
                ),
            )
        )

    return findings


def findings_to_markdown(findings: list[Finding]) -> str:
    """
    Render a readable Markdown report.
    """
    lines: list[str] = []
    lines.append("## Interpreted detections (rule-based, non-ML)\n")
    lines.append(
        "This report is generated from extracted DSP features. It is **not** a medical or incident-diagnosis system.\n"
    )

    # group by severity order
    order = {"critical": 0, "warning": 1, "notice": 2, "info": 3}
    findings_sorted = sorted(findings, key=lambda f: (order.get(f.severity, 9), f.key))

    for f in findings_sorted:
        lines.append(f"### {f.title}\n")
        lines.append(f"- **severity**: `{f.severity}`\n")
        lines.append(f"- **key**: `{f.key}`\n")
        lines.append(f"- **interpretation**: {f.interpretation}\n")
        if f.evidence:
            lines.append("- **evidence**:\n")
            for k, v in f.evidence.items():
                lines.append(f"  - **{k}**: `{v}`\n")
        lines.append("\n")

    return "".join(lines)


