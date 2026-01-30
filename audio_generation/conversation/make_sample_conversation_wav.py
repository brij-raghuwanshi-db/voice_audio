#!/usr/bin/env python3
"""
Generate a 60-second, 8kHz mono WAV with a 2-speaker back-and-forth and background noise.

Why this exists:
- We don't rely on external downloads/licensing.
- Uses only macOS `say` + Python stdlib (no ffmpeg/sox needed).

Output:
- data/samples/sample_conversation_8khz_60s/audio/sample_conversation_8khz_60s.wav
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
SAMPLE_DIR = REPO_ROOT / "data" / "samples" / "sample_conversation_8khz_60s"
OUT_WAV = SAMPLE_DIR / "audio" / "sample_conversation_8khz_60s.wav"
TMP_DIR = SAMPLE_DIR / "_tmp_say"

TARGET_SR = 8000
TARGET_SEC = 60.0


@dataclass(frozen=True)
class Utterance:
    key: str
    voice: str
    text: str
    gain: float = 0.9


def _run_say(text: str, voice: str, out_aiff: Path, rate_wpm: int = 175) -> None:
    out_aiff.parent.mkdir(parents=True, exist_ok=True)
    # `say` outputs AIFF when `-o` is used.
    subprocess.run(
        ["/usr/bin/say", "-v", voice, "-r", str(rate_wpm), "-o", str(out_aiff), text],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _afconvert_to_wav_8k_mono_pcm16(in_aiff: Path, out_wav: Path) -> None:
    """
    Convert `say` output into a standard WAV that Python can decode reliably.
    """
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
            f"Unexpected WAV format in {wav_path}: channels={nch}, sampwidth={sampwidth}"
        )
    return sr, frames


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
        # Trim leading portion that would start before 0
        src = src[-start:]
        start = 0
    end = min(len(dst), start + len(src))
    if end <= start:
        return
    si = 0
    for di in range(start, end):
        dst[di] = _clamp_i16(dst[di] + src[si])
        si += 1


def _make_lowpassed_noise(num_samples: int, sigma: float = 260.0, a: float = 0.992) -> array:
    """
    Simple 1st-order IIR low-pass on white noise to create "room-ish" background noise.
    """
    out = array("h", [0]) * num_samples
    y = 0.0
    for i in range(num_samples):
        x = random.gauss(0.0, sigma)
        y = a * y + (1.0 - a) * x
        out[i] = _clamp_i16(int(y))
    return out


def main() -> int:
    random.seed(7)  # deterministic output
    OUT_WAV.parent.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    # Two distinct macOS voices. We pick one US voice and one UK voice so they sound different
    # on most macOS installs.
    speaker_a = "Alex"
    speaker_b = "Daniel"

    speaker_a_rate = 178
    speaker_b_rate = 154

    utterances: list[Utterance] = [
        Utterance("a1", speaker_a, "Hey, can you hear me okay? There's a bit of noise on my end.", gain=0.95),
        Utterance("b1", speaker_b, "Yeah, I can hear you. Sounds like you're in a busy place. What's up?", gain=0.95),
        Utterance("a2", speaker_a, "Quick check-in. Did you see the notes I sent about the deployment window?", gain=0.95),
        Utterance("b2", speaker_b, "I did. The timing works, but we should warn support. Also, one more thing.", gain=0.95),
        Utterance("a3", speaker_a, "Mm-hm, go ahead.", gain=0.9),
        Utterance("b3", speaker_b, "The API change could affect the older clients. Let's keep the rollback plan ready.", gain=0.95),
        Utterance("a4", speaker_a, "Agreed. I'll add a short banner in the release message. Anything else?", gain=0.95),
        Utterance("b4", speaker_b, "No, that's it. Oh—sorry—one last question: should we rotate the keys tonight?", gain=0.95),
        Utterance("a5", speaker_a, "Not tonight. Let's do it after we confirm metrics are stable tomorrow morning.", gain=0.95),
        Utterance("b5", speaker_b, "Perfect. Thanks. I'll stay online in case anything looks off.", gain=0.95),
        # Short interjections for overlap realism
        Utterance("b_ack", speaker_b, "Right, yeah.", gain=0.85),
        Utterance("a_ack", speaker_a, "Yep.", gain=0.85),
    ]

    # Render each utterance with `say`, then decode+resample to 8kHz mono PCM16 array('h')
    rendered: dict[str, array] = {}
    lengths: dict[str, int] = {}

    for u in utterances:
        aiff = TMP_DIR / f"{u.key}.aiff"
        wav_8k = TMP_DIR / f"{u.key}.wav"
        rate = speaker_a_rate if u.voice == speaker_a else speaker_b_rate
        _run_say(u.text, u.voice, aiff, rate_wpm=rate)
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

    # Create an interactive schedule with a couple overlaps and backchannels.
    def sec_to_idx(s: float) -> int:
        return int(round(s * TARGET_SR))

    t = 0
    schedule: list[tuple[str, int]] = []
    # Sequential turns with pauses
    schedule.append(("a1", t))
    t += lengths["a1"] + sec_to_idx(0.35)
    schedule.append(("b1", t))
    t += lengths["b1"] + sec_to_idx(0.20)
    schedule.append(("a2", t))
    t += lengths["a2"] + sec_to_idx(0.18)
    # Slight overlap: b2 starts a bit before a2 ends (interrupt/interactive)
    schedule.append(("b2", t - sec_to_idx(0.25)))
    t += lengths["b2"] + sec_to_idx(0.10)
    schedule.append(("a3", t))
    t += lengths["a3"] + sec_to_idx(0.10)
    schedule.append(("b3", t))
    # Backchannel from A during B3
    schedule.append(("a_ack", t + sec_to_idx(1.20)))
    t += lengths["b3"] + sec_to_idx(0.22)
    schedule.append(("a4", t))
    # Backchannel from B during A4
    schedule.append(("b_ack", t + sec_to_idx(1.00)))
    t += lengths["a4"] + sec_to_idx(0.20)
    schedule.append(("b4", t))
    t += lengths["b4"] + sec_to_idx(0.18)
    schedule.append(("a5", t))
    t += lengths["a5"] + sec_to_idx(0.25)
    schedule.append(("b5", t))
    t += lengths["b5"]

    # Mix scheduled utterances into the speech bed
    for key, start in schedule:
        _mix_inplace(speech, rendered[key], start)

    # Make background noise (kept low so speech remains intelligible)
    noise = _make_lowpassed_noise(total_samples, sigma=300.0, a=0.992)

    # Fade-in/out a touch on noise (avoid hard edges)
    fade = sec_to_idx(0.20)
    for i in range(fade):
        g = i / max(1, fade)
        noise[i] = int(noise[i] * g)
        j = total_samples - 1 - i
        noise[j] = int(noise[j] * g)

    # Final mix
    out = array("h", [0]) * total_samples
    for i in range(total_samples):
        out[i] = _clamp_i16(speech[i] + noise[i])

    # Write WAV
    with wave.open(str(OUT_WAV), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(TARGET_SR)
        wf.writeframes(out.tobytes())

    # Basic sanity info
    size = OUT_WAV.stat().st_size
    print(f"Wrote: {OUT_WAV} ({size} bytes)")
    print(f"Format: mono, {TARGET_SR} Hz, 16-bit PCM, duration ~{TARGET_SEC:.1f}s")

    # Best-effort cleanup (keep tmp if debugging)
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


