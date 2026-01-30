#!/usr/bin/env python3
"""
Generate a 180-second, 8kHz mono WAV that mimics a multi-scenario 911 call with:
- multiple speakers (dispatcher, caller, bystander)
- overlaps/interruptions
- varied background environments and distinct acoustic events that drive non-ML DSP features:
  - siren-like tonal modulation (for bandpower/contrast/onsets/entropy)
  - train rumble + clacks (low-frequency energy + periodic onsets)
  - running/footsteps (impulse bursts -> onsets/flux/crest)
  - CPR compressions (regular 2 Hz rhythm -> tempo/onset_count)
  - crowd/traffic noise segments (flatness/entropy/centroid changes)

Output:
- data/samples/911_multi_scenario_180s/audio/911_multi_scenario_180s.wav

This uses only macOS `say` + `afconvert` + Python stdlib.
"""

from __future__ import annotations

import math
import os
import random
import subprocess
import wave
from array import array
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DIR = REPO_ROOT / "data" / "samples" / "911_multi_scenario_180s"
OUT_WAV = SAMPLE_DIR / "audio" / "911_multi_scenario_180s.wav"
TMP_DIR = SAMPLE_DIR / "_tmp_say_multi"

TARGET_SR = 8000
TARGET_SEC = 180.0


@dataclass(frozen=True)
class Utterance:
    key: str
    voice: str
    text: str
    gain: float = 0.95
    rate_wpm: int = 175


def _available_voices() -> set[str]:
    try:
        out = subprocess.check_output(["/usr/bin/say", "-v", "?"], text=True)
    except Exception:
        return set()
    voices: set[str] = set()
    for line in out.splitlines():
        name = line.split("#", 1)[0].strip().split("  ", 1)[0].strip()
        if name:
            voices.add(name)
    return voices


def _pick_voice(preferred: str, fallbacks: list[str]) -> str:
    voices = _available_voices()
    if preferred in voices:
        return preferred
    for v in fallbacks:
        if v in voices:
            return v
    return preferred


def _run_say(text: str, voice: str, out_aiff: Path, rate_wpm: int) -> None:
    out_aiff.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["/usr/bin/say", "-v", voice, "-r", str(rate_wpm), "-o", str(out_aiff), text],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _afconvert_to_wav_8k_mono_pcm16(in_aiff: Path, out_wav: Path) -> None:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "/usr/bin/afconvert",
            "-f",
            "WAVE",
            "-d",
            f"LEI16@{TARGET_SR}",
            "-c",
            "1",
            str(in_aiff),
            str(out_wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _read_wav_mono_pcm16(wav_path: Path) -> bytes:
    with wave.open(str(wav_path), "rb") as wf:
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != TARGET_SR:
            raise RuntimeError(f"Unexpected WAV format in {wav_path}")
        return wf.readframes(wf.getnframes())


def _pcm_bytes_to_i16_array(pcm16_mono: bytes) -> array:
    a = array("h")
    a.frombytes(pcm16_mono)
    return a


def _clamp_i16(x: int) -> int:
    if x > 32767:
        return 32767
    if x < -32768:
        return -32768
    return x


def _apply_gain_inplace(buf: array, gain: float) -> None:
    if gain == 1.0:
        return
    for i in range(len(buf)):
        buf[i] = _clamp_i16(int(round(buf[i] * gain)))


def _mix_inplace(dst: array, src: array, start: int) -> None:
    if start < 0:
        src = src[-start:]
        start = 0
    end = min(len(dst), start + len(src))
    if end <= start:
        return
    si = 0
    for di in range(start, end):
        dst[di] = _clamp_i16(dst[di] + src[si])
        si += 1


def _sec_to_idx(s: float) -> int:
    return int(round(s * TARGET_SR))


def _fade_in_out(buf: array, sr: int, fade_sec: float) -> None:
    n = len(buf)
    fade = int(round(sr * fade_sec))
    fade = max(1, min(fade, n // 2))
    for i in range(fade):
        g = i / float(fade)
        buf[i] = int(buf[i] * g)
        j = n - 1 - i
        buf[j] = int(buf[j] * g)


def _lowpassed_noise(num_samples: int, sigma: float, a: float, seed: int) -> array:
    random.seed(seed)
    out = array("h", [0]) * num_samples
    y = 0.0
    for i in range(num_samples):
        x = random.gauss(0.0, sigma)
        y = a * y + (1.0 - a) * x
        out[i] = _clamp_i16(int(y))
    return out


def _siren_segment(
    num_samples: int,
    sr: int,
    base_hz: float = 950.0,
    sweep_hz: float = 520.0,
    mod_hz: float = 1.2,
    amp_peak: float = 21000.0,
) -> array:
    """
    Siren-like tonal segment: frequency sweep + slow amplitude modulation.
    Designed to trigger non-ML siren heuristics (mid-band energy + 0.5–5 Hz modulation).
    """
    out = array("h", [0]) * num_samples
    phase = 0.0
    for i in range(num_samples):
        t = i / float(sr)
        # triangular sweep in [-1,1]
        tri = 2.0 * abs(2.0 * ((t * mod_hz) % 1.0) - 1.0) - 1.0
        f = base_hz + sweep_hz * tri
        phase += 2.0 * math.pi * f / sr
        amp = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(2.0 * math.pi * mod_hz * t))
        s = int(amp_peak * amp * math.sin(phase))
        out[i] = _clamp_i16(s)
    return out


def _train_segment(num_samples: int, sr: int, seed: int) -> array:
    """
    Train-like: low-frequency rumble + periodic clacks.
    """
    random.seed(seed)
    out = array("h", [0]) * num_samples
    # low rumble (two sines + noise)
    ph1 = 0.0
    ph2 = 0.0
    for i in range(num_samples):
        t = i / float(sr)
        ph1 += 2.0 * math.pi * 35.0 / sr
        ph2 += 2.0 * math.pi * 70.0 / sr
        rumble = 7000 * (0.6 * math.sin(ph1) + 0.4 * math.sin(ph2))
        n = random.gauss(0.0, 600.0)
        out[i] = _clamp_i16(int(rumble + n))

    # clacks (impulses) ~2.2 Hz with jitter
    period = int(sr / 2.2)
    idx = 0
    while idx < num_samples:
        idx += period + int(random.gauss(0, sr * 0.03))
        for k in range(0, int(sr * 0.03)):
            j = idx + k
            if 0 <= j < num_samples:
                env = 1.0 - (k / (sr * 0.03))
                out[j] = _clamp_i16(out[j] + int(12000 * env * (1 if (k % 2 == 0) else -1)))
    return out


def _footsteps_segment(num_samples: int, sr: int, seed: int, step_hz: float = 3.2) -> array:
    """
    Running footsteps: repeated short impulses (high onset/flux).
    """
    random.seed(seed)
    out = array("h", [0]) * num_samples
    period = int(sr / step_hz)
    idx = 0
    while idx < num_samples:
        # each step is a short thump with a little high-frequency edge
        thump_len = int(sr * 0.035)
        amp = random.uniform(9000, 15000)
        for k in range(thump_len):
            j = idx + k
            if j >= num_samples:
                break
            env = 1.0 - (k / max(1, thump_len))
            # thump + edge
            s = amp * env * (1.0 if (k % 3) else -1.0)
            out[j] = _clamp_i16(int(out[j] + s))
        idx += period + int(random.gauss(0, sr * 0.01))
    return out


def _cpr_segment(num_samples: int, sr: int, compress_hz: float = 2.0) -> array:
    """
    CPR compressions: regular impulses ~120 per minute (2 Hz).
    """
    out = array("h", [0]) * num_samples
    period = int(sr / compress_hz)
    idx = 0
    while idx < num_samples:
        hit_len = int(sr * 0.04)
        for k in range(hit_len):
            j = idx + k
            if j >= num_samples:
                break
            env = 1.0 - (k / max(1, hit_len))
            out[j] = _clamp_i16(out[j] + int(16000 * env))
        idx += period
    return out


def _glass_break_segment(num_samples: int, sr: int, seed: int) -> array:
    """
    Sharp transient burst (theft/break-in cue): high spectral flux/crest.
    """
    random.seed(seed)
    out = array("h", [0]) * num_samples
    for i in range(num_samples):
        # decaying noise burst
        t = i / float(sr)
        env = math.exp(-t / 0.12)
        n = random.gauss(0.0, 1.0)
        out[i] = _clamp_i16(int(22000 * env * n))
    return out


def main() -> int:
    random.seed(2025)
    OUT_WAV.parent.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    # Voices
    dispatcher_voice = _pick_voice("Alex", ["Daniel", "Eddy (English (US))", "Flo (English (US))", "Fred"])
    caller_voice = _pick_voice("Samantha", ["Flo (English (US))", "Ellen", "Alice", "Grandma (English (US))"])
    bystander_voice = _pick_voice("Daniel", ["Alex", "Eddy (English (UK))", "Flo (English (UK))", "Fred"])

    # Build a multi-scenario narrative across 180s
    utterances: list[Utterance] = [
        Utterance("d0", dispatcher_voice, "Nine-One-One. What's the address of your emergency?", gain=0.98, rate_wpm=165),
        Utterance("c0", caller_voice, "I'm at the station—there was a fight and someone collapsed!", gain=1.0, rate_wpm=200),
        Utterance("d1", dispatcher_voice, "Okay. Are you near a train platform? Tell me the exact location.", gain=0.98, rate_wpm=170),
        Utterance("b0", bystander_voice, "He's not responding! I think he's not breathing right!", gain=0.98, rate_wpm=190),
        Utterance("d2", dispatcher_voice, "Listen carefully. Check if he's breathing normally. Gasping is not normal.", gain=0.98, rate_wpm=168),
        Utterance("c1", caller_voice, "He's gasping… and there's a train coming—it's so loud!", gain=1.0, rate_wpm=205),
        Utterance("d3", dispatcher_voice, "Move a safe distance from the edge. Put me on speaker if you can.", gain=0.98, rate_wpm=165),
        # Theft / break-in branch
        Utterance("c2", caller_voice, "Wait—someone just grabbed my bag! Hey! Stop!", gain=1.0, rate_wpm=220),
        Utterance("b1", bystander_voice, "He's running! He's running that way!", gain=0.98, rate_wpm=210),
        Utterance("d4", dispatcher_voice, "Do not chase if it's unsafe. Stay with the patient. Start chest compressions now.", gain=0.98, rate_wpm=168),
        Utterance("c3", caller_voice, "Okay—I'm starting CPR. Tell me what to do.", gain=1.0, rate_wpm=195),
        Utterance("d5", dispatcher_voice, "Place your hands in the center of the chest. Push hard and fast. Count with me.", gain=0.98, rate_wpm=170),
        Utterance("c4", caller_voice, "One! Two! Three! Four!", gain=0.92, rate_wpm=160),
        Utterance("d6", dispatcher_voice, "Good. Keep going. You're doing great. Help is on the way.", gain=0.98, rate_wpm=165),
        # Siren / responders arrive
        Utterance("b2", bystander_voice, "I hear sirens! They're close!", gain=0.95, rate_wpm=180),
        Utterance("d7", dispatcher_voice, "Keep compressions going until responders take over.", gain=0.98, rate_wpm=160),
        # Crowd / chaos / reassurance
        Utterance("c5", caller_voice, "People are yelling—I'm trying to focus!", gain=1.0, rate_wpm=200),
        Utterance("d8", dispatcher_voice, "Focus on the counting. You can do this. Keep the rhythm.", gain=0.98, rate_wpm=165),
        Utterance("b3", bystander_voice, "Ma'am, here—I'll help. Switch with me on compressions.", gain=0.98, rate_wpm=175),
        Utterance("c6", caller_voice, "Okay—switching—go, go!", gain=0.98, rate_wpm=190),
        Utterance("d9", dispatcher_voice, "That's it. Hard and fast. Let the chest come all the way up.", gain=0.98, rate_wpm=165),
        # Wrap-up
        Utterance("b4", bystander_voice, "They're here! Paramedics are here!", gain=0.98, rate_wpm=175),
        Utterance("d10", dispatcher_voice, "Okay. Wave them down. I'll stay on the line.", gain=0.98, rate_wpm=155),
        # Post-arrival + continuing dialog through the siren window
        Utterance("d11", dispatcher_voice, "Tell the paramedics he was gasping and you started CPR. How old is he?", gain=0.98, rate_wpm=160),
        Utterance("c7", caller_voice, "He's forty-eight! I don't know his medical history!", gain=1.0, rate_wpm=200),
        Utterance("b5", bystander_voice, "They're putting pads on him—someone's clearing the crowd.", gain=0.96, rate_wpm=175),
        Utterance("d12", dispatcher_voice, "Okay. Stay nearby and answer their questions. Are you injured or in danger right now?", gain=0.98, rate_wpm=160),
        Utterance("c8", caller_voice, "No—just shaken. My bag is gone, but I'm staying here.", gain=0.98, rate_wpm=185),
        Utterance("d13", dispatcher_voice, "Understood. An officer will take the theft report. Do you see the suspect?", gain=0.98, rate_wpm=160),
        Utterance("b6", bystander_voice, "No, he disappeared into the tunnel entrance. It's too crowded.", gain=0.98, rate_wpm=175),
        Utterance("d14", dispatcher_voice, "Okay. Do not go after him. Focus on the scene safety and the patient.", gain=0.98, rate_wpm=158),
        Utterance("c9", caller_voice, "They're doing CPR now. The siren is still right here—it's hard to hear!", gain=1.0, rate_wpm=195),
        Utterance("d15", dispatcher_voice, "That's okay. I'm staying with you. Take a deep breath and tell me what they say.", gain=0.98, rate_wpm=158),
        Utterance("b7", bystander_voice, "They said they're giving oxygen. They're moving him away from the platform.", gain=0.98, rate_wpm=170),
        Utterance("d16", dispatcher_voice, "Good. If you can, move with them but keep a safe distance. Are you with the caller?", gain=0.98, rate_wpm=158),
        Utterance("c10", caller_voice, "Yes. We're walking—I'm trying not to trip. There's people everywhere.", gain=1.0, rate_wpm=190),
        Utterance("d17", dispatcher_voice, "Okay. Once you're in a quieter spot, tell me if you can hear me better.", gain=0.98, rate_wpm=155),
    ]

    rendered: dict[str, array] = {}
    lengths: dict[str, int] = {}

    for u in utterances:
        aiff = TMP_DIR / f"{u.key}.aiff"
        wav_8k = TMP_DIR / f"{u.key}.wav"
        _run_say(u.text, u.voice, aiff, rate_wpm=u.rate_wpm)
        _afconvert_to_wav_8k_mono_pcm16(aiff, wav_8k)
        pcm = _read_wav_mono_pcm16(wav_8k)
        arr = _pcm_bytes_to_i16_array(pcm)
        _apply_gain_inplace(arr, u.gain)
        rendered[u.key] = arr
        lengths[u.key] = len(arr)

    total_samples = int(TARGET_SR * TARGET_SEC)
    speech = array("h", [0]) * total_samples

    # Schedule across 180s with overlaps and pauses to exercise pause/segment features
    t = _sec_to_idx(1.0)
    schedule: list[tuple[str, int]] = []

    schedule.append(("d0", t))
    t += lengths["d0"] + _sec_to_idx(0.4)

    schedule.append(("c0", t))
    t += lengths["c0"] + _sec_to_idx(0.25)

    schedule.append(("d1", t))
    # bystander interrupts mid-sentence
    schedule.append(("b0", t + _sec_to_idx(1.1)))
    t += lengths["d1"] + _sec_to_idx(0.35)

    schedule.append(("d2", t))
    t += lengths["d2"] + _sec_to_idx(0.2)

    schedule.append(("c1", t))
    t += lengths["c1"] + _sec_to_idx(1.3)  # pause / chaos

    schedule.append(("d3", t))
    t += lengths["d3"] + _sec_to_idx(0.5)

    # theft branch with shouting + running overlaps
    schedule.append(("c2", t))
    schedule.append(("b1", t + _sec_to_idx(1.0)))
    t += max(lengths["c2"], lengths["b1"] + _sec_to_idx(0.2)) + _sec_to_idx(1.0)

    schedule.append(("d4", t))
    t += lengths["d4"] + _sec_to_idx(0.4)

    schedule.append(("c3", t))
    t += lengths["c3"] + _sec_to_idx(0.3)

    schedule.append(("d5", t))
    t += lengths["d5"] + _sec_to_idx(0.2)

    schedule.append(("c4", t))
    t += lengths["c4"] + _sec_to_idx(0.35)

    schedule.append(("d6", t))
    t += lengths["d6"] + _sec_to_idx(1.0)

    schedule.append(("b2", t))
    t += lengths["b2"] + _sec_to_idx(0.25)

    schedule.append(("d7", t))
    t += lengths["d7"] + _sec_to_idx(0.7)

    schedule.append(("c5", t))
    t += lengths["c5"] + _sec_to_idx(0.3)

    schedule.append(("d8", t))
    schedule.append(("b3", t + _sec_to_idx(2.0)))
    t += lengths["d8"] + _sec_to_idx(0.4)

    schedule.append(("c6", t))
    t += lengths["c6"] + _sec_to_idx(0.2)

    schedule.append(("d9", t))
    t += lengths["d9"] + _sec_to_idx(2.5)

    schedule.append(("b4", t))
    t += lengths["b4"] + _sec_to_idx(0.25)

    schedule.append(("d10", t))

    # Continue dialogue well past 1:25 to cover full 3 minutes (including during siren segment).
    t = max(t + lengths["d10"] + _sec_to_idx(8.0), _sec_to_idx(95.0))
    schedule.append(("d11", t))
    t += lengths["d11"] + _sec_to_idx(0.35)
    schedule.append(("c7", t))
    t += lengths["c7"] + _sec_to_idx(0.30)
    schedule.append(("b5", t))
    t += lengths["b5"] + _sec_to_idx(0.25)
    schedule.append(("d12", t))
    t += lengths["d12"] + _sec_to_idx(0.25)
    schedule.append(("c8", t))
    t += lengths["c8"] + _sec_to_idx(0.25)
    schedule.append(("d13", t))
    t += lengths["d13"] + _sec_to_idx(0.25)
    schedule.append(("b6", t))
    t += lengths["b6"] + _sec_to_idx(0.25)
    schedule.append(("d14", t))
    t += lengths["d14"] + _sec_to_idx(0.35)
    schedule.append(("c9", t))
    t += lengths["c9"] + _sec_to_idx(0.25)
    # overlap: dispatcher reassurance while caller speaks
    schedule.append(("d15", t - _sec_to_idx(0.8)))
    t += lengths["d15"] + _sec_to_idx(0.35)
    schedule.append(("b7", t))
    t += lengths["b7"] + _sec_to_idx(0.25)
    schedule.append(("d16", t))
    t += lengths["d16"] + _sec_to_idx(0.25)
    schedule.append(("c10", t))
    t += lengths["c10"] + _sec_to_idx(0.25)
    schedule.append(("d17", min(t, total_samples - lengths["d17"] - _sec_to_idx(1.0))))

    for key, start in schedule:
        _mix_inplace(speech, rendered[key], start)

    # Background bed: gentle room noise across entire call
    bed = _lowpassed_noise(total_samples, sigma=220.0, a=0.993, seed=11)
    _apply_gain_inplace(bed, 0.18)

    # Scene segments (overlaid)
    bg = array("h", [0]) * total_samples

    # 0–30s: train platform (train rumble + clacks)
    seg = _train_segment(_sec_to_idx(30), TARGET_SR, seed=21)
    _apply_gain_inplace(seg, 0.35)
    _mix_inplace(bg, seg, _sec_to_idx(0))

    # 30–60s: crowd/traffic (noisy + flatter spectrum)
    seg = _lowpassed_noise(_sec_to_idx(30), sigma=650.0, a=0.985, seed=22)
    _apply_gain_inplace(seg, 0.30)
    _mix_inplace(bg, seg, _sec_to_idx(30))

    # 55–58s: glass break transient (theft cue)
    seg = _glass_break_segment(_sec_to_idx(3), TARGET_SR, seed=23)
    _apply_gain_inplace(seg, 0.65)
    _mix_inplace(bg, seg, _sec_to_idx(55))

    # 56–66s: running footsteps burst
    seg = _footsteps_segment(_sec_to_idx(10), TARGET_SR, seed=24, step_hz=3.4)
    _apply_gain_inplace(seg, 0.55)
    _mix_inplace(bg, seg, _sec_to_idx(56))

    # 75–120s: CPR compressions (clear rhythm)
    seg = _cpr_segment(_sec_to_idx(45), TARGET_SR, compress_hz=2.0)
    _apply_gain_inplace(seg, 0.35)
    _mix_inplace(bg, seg, _sec_to_idx(75))

    # 90–150s: siren approaches (tonal modulation)
    # Keep it UNDER speech (per user request) but still detectable by non-ML heuristics.
    seg = _siren_segment(_sec_to_idx(60), TARGET_SR, base_hz=980.0, sweep_hz=620.0, mod_hz=1.2, amp_peak=20000.0)
    _apply_gain_inplace(seg, 0.35)
    _mix_inplace(bg, seg, _sec_to_idx(90))

    # 140–180s: calmer indoor-ish noise (lower sigma, add a touch of echo-like periodicity via low rumble)
    seg = _lowpassed_noise(_sec_to_idx(40), sigma=180.0, a=0.993, seed=25)
    _apply_gain_inplace(seg, 0.22)
    _mix_inplace(bg, seg, _sec_to_idx(140))

    # Final mix
    out = array("h", [0]) * total_samples
    for i in range(total_samples):
        out[i] = _clamp_i16(speech[i] + bed[i] + bg[i])

    _fade_in_out(out, TARGET_SR, fade_sec=0.25)

    with wave.open(str(OUT_WAV), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(TARGET_SR)
        wf.writeframes(out.tobytes())

    size = OUT_WAV.stat().st_size
    print(f"Wrote: {OUT_WAV} ({size} bytes)")
    print(f"Format: mono, {TARGET_SR} Hz, 16-bit PCM, duration ~{TARGET_SEC:.1f}s")
    print("Scenarios embedded: train + crowd/traffic + glass break + running + CPR + siren + multi-speaker dialogue")

    if os.environ.get("KEEP_SAY_TMP") != "1":
        for p in TMP_DIR.glob("*.aiff"):
            try:
                p.unlink()
            except OSError:
                pass
        for p in TMP_DIR.glob("*.wav"):
            try:
                p.unlink()
            except OSError:
                pass
        try:
            TMP_DIR.rmdir()
        except OSError:
            pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())


