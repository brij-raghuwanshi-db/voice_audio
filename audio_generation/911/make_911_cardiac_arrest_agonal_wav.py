#!/usr/bin/env python3
"""
Generate a 60-second, 8kHz mono WAV simulating a 911 emergency call
with dispatcher and caller, including background noise and stress signals.

This creates a synthetic cardiac arrest scenario with agonal breathing detection.

Output:
- data/samples/911_cardiac_arrest_agonal_60s/audio/911_cardiac_arrest_agonal_60s.wav
"""

from __future__ import annotations

import os
import random
import subprocess
import wave
from array import array
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DIR = REPO_ROOT / "data" / "samples" / "911_cardiac_arrest_agonal_60s"
OUT_WAV = SAMPLE_DIR / "audio" / "911_cardiac_arrest_agonal_60s.wav"
TMP_DIR = SAMPLE_DIR / "_tmp_say"

TARGET_SR = 8000
TARGET_SEC = 60.0


@dataclass(frozen=True)
class Utterance:
    key: str
    voice: str
    text: str
    gain: float = 0.9
    rate_wpm: int = 175


def _available_voices() -> set[str]:
    """
    Return the set of voice names installed for macOS `say`.
    """
    try:
        out = subprocess.check_output(["/usr/bin/say", "-v", "?"], text=True)
    except Exception:
        return set()
    voices: set[str] = set()
    for line in out.splitlines():
        # Format looks like: "Daniel              en_GB    # Hello! My name is Daniel."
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
    # Last resort: use preferred anyway (say will error clearly)
    return preferred


def _run_say(text: str, voice: str, out_aiff: Path, rate_wpm: int = 175) -> None:
    out_aiff.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["/usr/bin/say", "-v", voice, "-r", str(rate_wpm), "-o", str(out_aiff), text],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _afconvert_to_wav_8k_mono_pcm16(in_aiff: Path, out_wav: Path) -> None:
    """Convert `say` output into standard WAV PCM16 8kHz mono."""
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


def _read_wav_mono_pcm16(wav_path: Path) -> tuple[int, bytes]:
    with wave.open(str(wav_path), "rb") as wf:
        nch = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        sr = wf.getframerate()
        frames = wf.readframes(wf.getnframes())
        if nch != 1 or sampwidth != 2:
            raise RuntimeError(
                f"Unexpected WAV format: channels={nch}, sampwidth={sampwidth}"
            )
        return sr, frames


def _pcm_bytes_to_i16_array(pcm16_mono: bytes) -> array:
    a = array("h")
    a.frombytes(pcm16_mono)
    return a


def _clamp_i16(x: int) -> int:
    return max(-32768, min(32767, x))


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


def _make_agonal_breathing(num_samples: int, sr: int = 8000) -> array:
    """
    Synthetic agonal breathing pattern:
    - Irregular, gasping breaths
    - 6-10 seconds between gasps
    - Harsh, noisy waveform
    """
    out = array("h", [0]) * num_samples
    random.seed(9)

    breath_interval = sr * random.uniform(6, 10)  # 6-10 seconds between gasps
    t = 0

    while t < num_samples:
        gasp_duration = int(sr * random.uniform(0.5, 1.2))  # 0.5-1.2 seconds
        gasp_samples = min(gasp_duration, num_samples - t)

        for i in range(gasp_samples):
            amplitude = 3000 * (1 - abs(2 * i / gasp_samples - 1))  # triangle envelope
            noise = random.gauss(0, 500)
            low_freq = amplitude * (0.6 * (1 if (i % 20) < 10 else -1))
            out[t + i] = _clamp_i16(int(low_freq + noise))

        pause = int(breath_interval + random.gauss(0, sr * 0.5))
        t += gasp_samples + pause

    return out


def _make_background_noise(num_samples: int, sigma: float = 350.0, a: float = 0.990) -> array:
    """Low-passed white noise for ambient room noise."""
    out = array("h", [0]) * num_samples
    y = 0.0
    for i in range(num_samples):
        x = random.gauss(0.0, sigma)
        y = a * y + (1.0 - a) * x
        out[i] = _clamp_i16(int(y))
    return out


def main() -> int:
    random.seed(42)  # deterministic output
    OUT_WAV.parent.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    # Voices: dispatcher (calm, professional), caller (panicked, stressed).
    # Use fallbacks so this works even if a preferred voice isn't installed.
    dispatcher_voice = _pick_voice("Alex", ["Daniel", "Eddy (English (US))", "Flo (English (US))", "Fred"])
    caller_voice = _pick_voice("Samantha", ["Flo (English (US))", "Ellen", "Alice", "Grandma (English (US))"])

    dispatcher_rate = 165
    caller_rate = 195

    utterances: list[Utterance] = [
        Utterance(
            "d1",
            dispatcher_voice,
            "911, where is your emergency?",
            gain=0.98,
            rate_wpm=dispatcher_rate,
        ),
        Utterance(
            "c1",
            caller_voice,
            "Oh my god, oh my god! My husband! He's not breathing!",
            gain=1.0,
            rate_wpm=caller_rate + 20,
        ),
        Utterance(
            "d2",
            dispatcher_voice,
            "Okay, stay calm. What's your address?",
            gain=0.98,
            rate_wpm=dispatcher_rate,
        ),
        Utterance(
            "c2",
            caller_voice,
            "1234 Maple Street! Please hurry! He's making weird sounds!",
            gain=1.0,
            rate_wpm=caller_rate + 15,
        ),
        Utterance(
            "d3",
            dispatcher_voice,
            "Help is on the way. Is he conscious?",
            gain=0.98,
            rate_wpm=dispatcher_rate + 10,
        ),
        Utterance(
            "c3",
            caller_voice,
            "No! His eyes are closed! He's making gasping sounds!",
            gain=1.0,
            rate_wpm=caller_rate + 10,
        ),
        Utterance(
            "d4",
            dispatcher_voice,
            "Okay, listen carefully. Lay him flat on his back. I'll guide you through CPR.",
            gain=0.98,
            rate_wpm=dispatcher_rate + 5,
        ),
        Utterance(
            "c4",
            caller_voice,
            "Okay, okay. He's on his back.",
            gain=0.95,
            rate_wpm=caller_rate,
        ),
        Utterance(
            "d5",
            dispatcher_voice,
            "Place your hands in the center of his chest. Push hard and fast. I'll count with you.",
            gain=0.98,
            rate_wpm=dispatcher_rate,
        ),
        Utterance(
            "c5",
            caller_voice,
            "One, two, three, four, five...",
            gain=0.90,
            rate_wpm=caller_rate - 20,
        ),
        Utterance(
            "d6",
            dispatcher_voice,
            "Keep going. You're doing great. Help will be there in two minutes.",
            gain=0.98,
            rate_wpm=dispatcher_rate,
        ),
        Utterance("c_sob", caller_voice, "Please, please...", gain=0.85, rate_wpm=150),
        Utterance("d_ack", dispatcher_voice, "Keep going.", gain=0.90, rate_wpm=dispatcher_rate),
    ]

    rendered: dict[str, array] = {}
    lengths: dict[str, int] = {}

    for u in utterances:
        aiff = TMP_DIR / f"{u.key}.aiff"
        wav_8k = TMP_DIR / f"{u.key}.wav"

        _run_say(u.text, u.voice, aiff, rate_wpm=u.rate_wpm)
        _afconvert_to_wav_8k_mono_pcm16(aiff, wav_8k)

        in_sr, pcm = _read_wav_mono_pcm16(wav_8k)
        if in_sr != TARGET_SR:
            raise RuntimeError(f"afconvert produced sr={in_sr}, expected {TARGET_SR}")

        arr = _pcm_bytes_to_i16_array(pcm)
        _apply_gain_inplace(arr, u.gain)
        rendered[u.key] = arr
        lengths[u.key] = len(arr)

    total_samples = int(TARGET_SR * TARGET_SEC)
    speech = array("h", [0]) * total_samples

    def sec_to_idx(s: float) -> int:
        return int(round(s * TARGET_SR))

    t = 0
    schedule: list[tuple[str, int]] = []

    schedule.append(("d1", t))
    t += lengths["d1"] + sec_to_idx(0.3)
    schedule.append(("c1", t))
    t += lengths["c1"] + sec_to_idx(0.2)
    schedule.append(("d2", t))
    t += lengths["d2"] + sec_to_idx(0.25)
    schedule.append(("c2", t))
    t += lengths["c2"] + sec_to_idx(0.15)
    schedule.append(("d3", t))
    t += lengths["d3"] + sec_to_idx(0.20)
    schedule.append(("c3", t))
    schedule.append(("c_sob", t + sec_to_idx(2.5)))  # overlap sob
    t += lengths["c3"] + sec_to_idx(0.18)
    schedule.append(("d4", t))
    t += lengths["d4"] + sec_to_idx(0.25)
    schedule.append(("c4", t))
    t += lengths["c4"] + sec_to_idx(0.15)
    schedule.append(("d5", t))
    t += lengths["d5"] + sec_to_idx(0.20)
    schedule.append(("c5", t))
    schedule.append(("d_ack", t + sec_to_idx(3.0)))
    t += lengths["c5"] + sec_to_idx(0.30)
    schedule.append(("d6", t))

    for key, start in schedule:
        _mix_inplace(speech, rendered[key], start)

    agonal = _make_agonal_breathing(total_samples, TARGET_SR)
    _apply_gain_inplace(agonal, 0.35)

    noise = _make_background_noise(total_samples, sigma=400.0, a=0.990)
    _apply_gain_inplace(noise, 0.25)

    fade = sec_to_idx(0.25)
    for i in range(fade):
        g = i / max(1, fade)
        noise[i] = int(noise[i] * g)
        agonal[i] = int(agonal[i] * g)
        j = total_samples - 1 - i
        noise[j] = int(noise[j] * g)
        agonal[j] = int(agonal[j] * g)

    out = array("h", [0]) * total_samples
    for i in range(total_samples):
        out[i] = _clamp_i16(speech[i] + agonal[i] + noise[i])

    with wave.open(str(OUT_WAV), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(TARGET_SR)
        wf.writeframes(out.tobytes())

    size = OUT_WAV.stat().st_size
    print(f"Wrote: {OUT_WAV} ({size} bytes)")
    print(f"Format: mono, {TARGET_SR} Hz, 16-bit PCM, duration ~{TARGET_SEC:.1f}s")
    print("\nScenario: Cardiac arrest with agonal breathing detection")
    print("  - Agonal breathing present in background (target for ML model)")
    print("  - Panicked caller speech patterns")
    print("  - Dispatcher CPR coaching")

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


