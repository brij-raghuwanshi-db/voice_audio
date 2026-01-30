from __future__ import annotations

import base64
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class WavInfo:
    path: str
    sample_rate: int
    channels: int
    sampwidth_bytes: int
    nframes: int
    duration_sec: float
    bit_rate_bps: int


def read_wav_pcm16(path: str) -> tuple[WavInfo, np.ndarray]:
    """
    Read a PCM WAV via stdlib `wave` and return:
    - WavInfo
    - audio float32 mono array in [-1, 1]

    Supports:
    - 16-bit PCM WAV (common telephony exports)
    """
    p = Path(path)
    with wave.open(str(p), "rb") as wf:
        channels = int(wf.getnchannels())
        sr = int(wf.getframerate())
        sampwidth = int(wf.getsampwidth())  # bytes
        nframes = int(wf.getnframes())
        raw = wf.readframes(nframes)

    if sampwidth != 2:
        raise ValueError(f"Only 16-bit PCM WAV supported; got sampwidth={sampwidth} bytes for {path}")

    x = np.frombuffer(raw, dtype="<i2")
    if channels == 2:
        x = x.reshape(-1, 2).mean(axis=1)
    elif channels != 1:
        raise ValueError(f"Only mono/stereo supported; got channels={channels} for {path}")

    x = x.astype(np.float32) / 32768.0
    duration = nframes / float(sr) if sr > 0 else 0.0
    bit_rate_bps = sr * channels * sampwidth * 8

    info = WavInfo(
        path=str(p),
        sample_rate=sr,
        channels=channels,
        sampwidth_bytes=sampwidth,
        nframes=nframes,
        duration_sec=duration,
        bit_rate_bps=bit_rate_bps,
    )
    return info, x


def read_bytes_base64(path: str) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")


