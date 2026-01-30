from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


def frame_signal(
    y: np.ndarray,
    frame_length: int,
    hop_length: int,
) -> np.ndarray:
    """
    Return frames as shape (n_frames, frame_length) using zero-padding at end.
    """
    if y.ndim != 1:
        raise ValueError("frame_signal expects mono 1D signal")
    if frame_length <= 0 or hop_length <= 0:
        raise ValueError("frame_length and hop_length must be positive")

    n = int(y.shape[0])
    if n == 0:
        return np.zeros((0, frame_length), dtype=np.float32)

    n_frames = 1 + int(math.ceil(max(0, n - frame_length) / hop_length))
    pad_len = max(0, (n_frames - 1) * hop_length + frame_length - n)
    y_pad = np.pad(y.astype(np.float32, copy=False), (0, pad_len), mode="constant")

    idx = np.arange(frame_length)[None, :] + hop_length * np.arange(n_frames)[:, None]
    return y_pad[idx]


def hann_window(n: int) -> np.ndarray:
    if n <= 1:
        return np.ones((n,), dtype=np.float32)
    return (0.5 - 0.5 * np.cos(2.0 * np.pi * np.arange(n) / (n - 1))).astype(np.float32)


@dataclass(frozen=True)
class StftResult:
    freqs_hz: np.ndarray  # (n_bins,)
    times_sec: np.ndarray  # (n_frames,)
    mag: np.ndarray  # (n_frames, n_bins)
    power: np.ndarray  # (n_frames, n_bins)


def stft_mag_power(
    y: np.ndarray,
    sr: int,
    n_fft: int,
    hop_length: int,
    win_length: int,
) -> StftResult:
    frames = frame_signal(y, frame_length=win_length, hop_length=hop_length)
    if frames.shape[0] == 0:
        freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)
        return StftResult(freqs, np.zeros((0,), dtype=np.float32), np.zeros((0, freqs.size)), np.zeros((0, freqs.size)))

    w = hann_window(win_length)[None, :]
    frames_w = frames * w
    if n_fft < win_length:
        n_fft = int(2 ** math.ceil(math.log2(win_length)))

    spec = np.fft.rfft(frames_w, n=n_fft, axis=1)
    mag = np.abs(spec).astype(np.float32)
    power = (mag ** 2).astype(np.float32)

    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr).astype(np.float32)
    times = (np.arange(frames.shape[0]) * hop_length / float(sr)).astype(np.float32)
    return StftResult(freqs_hz=freqs, times_sec=times, mag=mag, power=power)


def zcr(frames: np.ndarray) -> np.ndarray:
    """
    Zero crossing rate per frame (0..1).
    """
    if frames.size == 0:
        return np.zeros((0,), dtype=np.float32)
    s = np.sign(frames)
    s[s == 0] = 1
    return (np.mean(s[:, 1:] != s[:, :-1], axis=1)).astype(np.float32)


def rms(frames: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    if frames.size == 0:
        return np.zeros((0,), dtype=np.float32)
    return np.sqrt(np.mean(frames * frames, axis=1) + eps).astype(np.float32)


def energy(frames: np.ndarray) -> np.ndarray:
    if frames.size == 0:
        return np.zeros((0,), dtype=np.float32)
    return np.sum(frames * frames, axis=1).astype(np.float32)


def spectral_centroid(freqs: np.ndarray, mag: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    num = np.sum(mag * freqs[None, :], axis=1)
    den = np.sum(mag, axis=1) + eps
    return (num / den).astype(np.float32)


def spectral_bandwidth(freqs: np.ndarray, mag: np.ndarray, centroid: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    den = np.sum(mag, axis=1) + eps
    var = np.sum(mag * (freqs[None, :] - centroid[:, None]) ** 2, axis=1) / den
    return np.sqrt(np.maximum(var, 0.0)).astype(np.float32)


def spectral_rolloff(freqs: np.ndarray, power: np.ndarray, roll_percent: float = 0.85) -> np.ndarray:
    if power.size == 0:
        return np.zeros((0,), dtype=np.float32)
    cumsum = np.cumsum(power, axis=1)
    total = cumsum[:, -1:]
    thresh = roll_percent * total
    idx = (cumsum >= thresh).argmax(axis=1)
    return freqs[idx].astype(np.float32)


def spectral_flatness(power: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    if power.size == 0:
        return np.zeros((0,), dtype=np.float32)
    p = np.maximum(power, eps)
    gm = np.exp(np.mean(np.log(p), axis=1))
    am = np.mean(p, axis=1) + eps
    return (gm / am).astype(np.float32)


def spectral_flux(mag: np.ndarray) -> np.ndarray:
    if mag.shape[0] <= 1:
        return np.zeros((mag.shape[0],), dtype=np.float32)
    diff = mag[1:, :] - mag[:-1, :]
    flux = np.sqrt(np.sum(diff * diff, axis=1))
    flux = np.concatenate([[0.0], flux.astype(np.float32)])
    return flux.astype(np.float32)


def hz_to_mel(hz: np.ndarray) -> np.ndarray:
    return 2595.0 * np.log10(1.0 + hz / 700.0)


def mel_to_hz(mel: np.ndarray) -> np.ndarray:
    return 700.0 * (10.0 ** (mel / 2595.0) - 1.0)


def mel_filterbank(
    sr: int,
    n_fft: int,
    n_mels: int,
    fmin: float = 0.0,
    fmax: float | None = None,
) -> np.ndarray:
    """
    Triangular mel filterbank matrix (n_mels, n_bins).
    """
    if fmax is None:
        fmax = sr / 2.0
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)
    mels = hz_to_mel(np.array([fmin, fmax], dtype=np.float32))
    mel_points = np.linspace(mels[0], mels[1], n_mels + 2)
    hz_points = mel_to_hz(mel_points)
    bin_idx = np.floor((n_fft + 1) * hz_points / sr).astype(int)
    bin_idx = np.clip(bin_idx, 0, freqs.size - 1)

    fb = np.zeros((n_mels, freqs.size), dtype=np.float32)
    for m in range(n_mels):
        left, center, right = bin_idx[m], bin_idx[m + 1], bin_idx[m + 2]
        if center <= left:
            center = left + 1
        if right <= center:
            right = center + 1
        right = min(right, freqs.size - 1)

        # rising slope
        for k in range(left, center):
            fb[m, k] = (k - left) / max(1, (center - left))
        # falling slope
        for k in range(center, right):
            fb[m, k] = (right - k) / max(1, (right - center))

    # normalize filters to unit area (roughly)
    enorm = 2.0 / (hz_points[2 : n_mels + 2] - hz_points[:n_mels])
    fb *= enorm[:, None].astype(np.float32)
    return fb


def dct_type_2(x: np.ndarray, n_out: int) -> np.ndarray:
    """
    Minimal DCT-II (orthonormal-ish scaling) to avoid scipy dependency.
    x: (n_frames, n_in)
    returns: (n_frames, n_out)
    """
    n_frames, n_in = x.shape
    k = np.arange(n_out)[:, None]
    n = np.arange(n_in)[None, :]
    basis = np.cos(np.pi / n_in * (n + 0.5) * k).astype(np.float32)  # (n_out, n_in)
    out = x @ basis.T  # (n_frames, n_out)
    out[:, 0] *= 1.0 / math.sqrt(2.0)
    out *= math.sqrt(2.0 / n_in)
    return out.astype(np.float32)


def mfcc(
    power: np.ndarray,
    sr: int,
    n_fft: int,
    n_mels: int = 40,
    n_mfcc: int = 13,
    fmin: float = 20.0,
    fmax: float | None = None,
    eps: float = 1e-10,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Returns (mfcc, mel_energies_db)
    - mfcc: (n_frames, n_mfcc)
    - mel_energies_db: (n_frames, n_mels)
    """
    fb = mel_filterbank(sr, n_fft, n_mels, fmin=fmin, fmax=fmax)
    mel = power @ fb.T
    mel = np.maximum(mel, eps)
    mel_db = np.log(mel).astype(np.float32)
    cep = dct_type_2(mel_db, n_out=n_mfcc)
    return cep.astype(np.float32), mel_db


def delta(feat: np.ndarray, width: int = 9) -> np.ndarray:
    """
    Regression delta features along time axis for feat (n_frames, n_dim).
    """
    if feat.shape[0] == 0:
        return feat.copy()
    width = int(width)
    if width < 3 or width % 2 == 0:
        width = 9
    half = width // 2
    denom = 2.0 * sum(i * i for i in range(1, half + 1))
    padded = np.pad(feat, ((half, half), (0, 0)), mode="edge")
    out = np.zeros_like(feat, dtype=np.float32)
    for t in range(feat.shape[0]):
        acc = 0.0
        for i in range(1, half + 1):
            acc += i * (padded[t + half + i] - padded[t + half - i])
        out[t] = acc / denom
    return out.astype(np.float32)


def pitch_autocorr(
    frames: np.ndarray,
    sr: int,
    fmin: float = 50.0,
    fmax: float = 400.0,
    voiced_rms_thresh_db: float = -35.0,
    voiced_corr_thresh: float = 0.3,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Simple non-ML pitch tracker using autocorrelation peak picking.

    Returns:
    - f0_hz: (n_frames,) float32, NaN for unvoiced
    - voiced_prob_like: (n_frames,) float32 in [0,1] (heuristic)
    """
    n_frames, n = frames.shape if frames.ndim == 2 else (0, 0)
    if n_frames == 0:
        return np.zeros((0,), dtype=np.float32), np.zeros((0,), dtype=np.float32)

    frame_rms = rms(frames)
    max_r = float(np.max(frame_rms)) if frame_rms.size else 0.0
    max_r = max(max_r, 1e-8)
    db = 20.0 * np.log10(frame_rms / max_r + 1e-12)

    lag_min = int(sr / fmax)
    lag_max = int(sr / fmin)
    lag_min = max(lag_min, 1)
    lag_max = min(lag_max, n - 2)
    if lag_max <= lag_min:
        return np.full((n_frames,), np.nan, dtype=np.float32), np.zeros((n_frames,), dtype=np.float32)

    f0 = np.full((n_frames,), np.nan, dtype=np.float32)
    vp = np.zeros((n_frames,), dtype=np.float32)

    for i in range(n_frames):
        if db[i] < voiced_rms_thresh_db:
            continue
        x = frames[i].astype(np.float32, copy=False)
        x = x - float(np.mean(x))
        # autocorrelation
        ac = np.correlate(x, x, mode="full")[n - 1 :]
        if ac[0] <= 1e-8:
            continue
        seg = ac[lag_min:lag_max]
        j = int(np.argmax(seg)) + lag_min
        peak = float(ac[j] / (ac[0] + 1e-12))
        vp[i] = min(1.0, max(0.0, peak))
        if peak >= voiced_corr_thresh:
            f0[i] = float(sr) / float(j)

    return f0, vp


def hnr_from_pitch(frames: np.ndarray, sr: int, f0_hz: np.ndarray) -> np.ndarray:
    """
    Approximate HNR (dB) from autocorrelation peak at the pitch period.
    Returns per-frame HNR, NaN where unvoiced.
    """
    if frames.shape[0] == 0:
        return np.zeros((0,), dtype=np.float32)
    n = frames.shape[1]
    out = np.full((frames.shape[0],), np.nan, dtype=np.float32)
    for i in range(frames.shape[0]):
        f0 = float(f0_hz[i]) if i < f0_hz.size else float("nan")
        if not np.isfinite(f0) or f0 <= 0:
            continue
        lag = int(round(sr / f0))
        if lag <= 0 or lag >= n:
            continue
        x = frames[i].astype(np.float32, copy=False)
        x = x - float(np.mean(x))
        ac = np.correlate(x, x, mode="full")[n - 1 :]
        r0 = float(ac[0]) + 1e-12
        rp = float(ac[lag])
        # harmonic energy ~ rp, noise energy ~ r0 - rp (very rough)
        hn = max(rp, 1e-12)
        nn = max(r0 - rp, 1e-12)
        out[i] = 10.0 * math.log10(hn / nn)
    return out.astype(np.float32)


def echo_score(y: np.ndarray, sr: int, min_delay_ms: float = 50.0, max_delay_ms: float = 200.0) -> float:
    """
    Heuristic echo score: max normalized autocorrelation between 50-200ms.
    """
    if y.size == 0:
        return 0.0
    x = y.astype(np.float32, copy=False)
    x = x - float(np.mean(x))
    n = x.size
    # downsample for speed if long
    if n > sr * 60:
        x = x[: sr * 60]
        n = x.size
    ac = np.correlate(x, x, mode="full")[n - 1 :]
    r0 = float(ac[0]) + 1e-12
    lag_min = int(sr * (min_delay_ms / 1000.0))
    lag_max = int(sr * (max_delay_ms / 1000.0))
    lag_max = min(lag_max, n - 1)
    if lag_max <= lag_min:
        return 0.0
    peak = float(np.max(ac[lag_min:lag_max]))
    return float(max(0.0, min(1.0, peak / r0)))


def spectral_entropy(power: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """
    Spectral entropy per frame (0..log(N)), normalized later if desired.
    """
    if power.size == 0:
        return np.zeros((0,), dtype=np.float32)
    p = np.maximum(power, eps)
    psum = np.sum(p, axis=1, keepdims=True) + eps
    pn = p / psum
    ent = -np.sum(pn * np.log(pn + eps), axis=1)
    return ent.astype(np.float32)


def spectral_crest(power: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """
    Spectral crest factor per frame: max(power)/mean(power).
    """
    if power.size == 0:
        return np.zeros((0,), dtype=np.float32)
    mx = np.max(power, axis=1)
    mn = np.mean(power, axis=1) + eps
    return (mx / mn).astype(np.float32)


def spectral_slope(freqs: np.ndarray, mag: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """
    Spectral slope per frame via linear regression of log(mag) vs freq.
    Units: log-magnitude per Hz.
    """
    if mag.size == 0:
        return np.zeros((0,), dtype=np.float32)
    x = freqs.astype(np.float32)
    x = x - float(np.mean(x))
    xx = float(np.sum(x * x)) + eps
    y = np.log(np.maximum(mag, eps)).astype(np.float32)
    y = y - np.mean(y, axis=1, keepdims=True)
    slope = (y @ x) / xx
    return slope.astype(np.float32)


def spectral_contrast(
    freqs: np.ndarray,
    mag: np.ndarray,
    n_bands: int = 6,
    fmin: float = 100.0,
    fmax: float | None = None,
) -> np.ndarray:
    """
    Approximate spectral contrast per frame across logarithmic frequency bands.
    Returns shape (n_frames, n_bands) in dB-like units.
    """
    if mag.size == 0:
        return np.zeros((0, n_bands), dtype=np.float32)
    if fmax is None:
        fmax = float(freqs[-1])
    fmin = max(1.0, float(fmin))
    fmax = max(fmin * 1.01, float(fmax))
    edges = np.geomspace(fmin, fmax, n_bands + 1)
    out = np.zeros((mag.shape[0], n_bands), dtype=np.float32)
    for b in range(n_bands):
        lo, hi = edges[b], edges[b + 1]
        m = (freqs >= lo) & (freqs < hi)
        if not np.any(m):
            continue
        band = mag[:, m]
        # use quantiles as peak/valley proxies
        hi_q = np.quantile(band, 0.95, axis=1)
        lo_q = np.quantile(band, 0.05, axis=1)
        out[:, b] = 20.0 * np.log10((hi_q + 1e-10) / (lo_q + 1e-10))
    return out.astype(np.float32)


def skewness(x: np.ndarray, eps: float = 1e-12) -> float:
    x = np.asarray(x, dtype=np.float32)
    if x.size == 0:
        return float("nan")
    mu = float(np.mean(x))
    s = float(np.std(x)) + eps
    return float(np.mean(((x - mu) / s) ** 3))


def kurtosis_excess(x: np.ndarray, eps: float = 1e-12) -> float:
    x = np.asarray(x, dtype=np.float32)
    if x.size == 0:
        return float("nan")
    mu = float(np.mean(x))
    s = float(np.std(x)) + eps
    return float(np.mean(((x - mu) / s) ** 4) - 3.0)


def amplitude_entropy(y: np.ndarray, n_bins: int = 128, eps: float = 1e-12) -> float:
    """
    Shannon entropy of amplitude histogram (higher => more noise-like / diverse amplitudes).
    """
    if y.size == 0:
        return float("nan")
    hist, _edges = np.histogram(y, bins=int(n_bins), range=(-1.0, 1.0), density=False)
    p = hist.astype(np.float32)
    p = p / (float(np.sum(p)) + eps)
    return float(-np.sum(p * np.log(p + eps)))


def levinson_durbin(r: np.ndarray, order: int) -> np.ndarray:
    """
    Levinson-Durbin recursion for LPC.
    r: autocorrelation vector length >= order+1
    returns LPC coefficients a of length order+1 with a[0]=1
    """
    r = np.asarray(r, dtype=np.float64)
    if r.size < order + 1:
        raise ValueError("autocorrelation vector too short for requested order")
    if r[0] <= 0:
        # Degenerate
        a = np.zeros((order + 1,), dtype=np.float64)
        a[0] = 1.0
        return a

    a = np.zeros((order + 1,), dtype=np.float64)
    e = float(r[0])
    a[0] = 1.0
    for i in range(1, order + 1):
        acc = 0.0
        for j in range(1, i):
            acc += a[j] * r[i - j]
        k = -(r[i] + acc) / (e + 1e-12)
        a_prev = a.copy()
        a[i] = k
        for j in range(1, i):
            a[j] = a_prev[j] + k * a_prev[i - j]
        e *= (1.0 - k * k)
        if e <= 1e-12:
            break
    return a


def formants_lpc(
    frames: np.ndarray,
    sr: int,
    f_min_hz: float = 90.0,
    f_max_hz: float | None = None,
    lpc_order: int | None = None,
    stride: int = 3,
) -> np.ndarray:
    """
    Estimate formant frequencies (F1..F3) using LPC on a subset of frames.
    Returns array shape (3,) with median formant frequencies in Hz (NaN if not enough).

    Notes:
    - Telephony 8kHz limits reliable formants above ~3.4kHz.
    - This is non-ML and can be sensitive; treat as approximate.
    """
    if frames.size == 0:
        return np.array([np.nan, np.nan, np.nan], dtype=np.float32)
    if f_max_hz is None:
        f_max_hz = min(3400.0, sr / 2.0 - 50.0)
    if lpc_order is None:
        # Rule of thumb: ~2 + sr/1000
        lpc_order = int(2 + sr / 1000)
        lpc_order = max(8, min(14, lpc_order))

    formant_list: list[list[float]] = []
    for i in range(0, frames.shape[0], max(1, int(stride))):
        x = frames[i].astype(np.float64, copy=False)
        x = x - float(np.mean(x))
        if float(np.std(x)) < 1e-4:
            continue
        # pre-emphasis helps for formants
        x = np.append(x[0], x[1:] - 0.97 * x[:-1])

        # autocorrelation up to order
        r = np.correlate(x, x, mode="full")[x.size - 1 : x.size - 1 + lpc_order + 1]
        try:
            a = levinson_durbin(r, lpc_order)
        except Exception:
            continue
        # roots of LPC polynomial
        roots = np.roots(a)
        roots = roots[np.imag(roots) >= 0.0]
        ang = np.arctan2(np.imag(roots), np.real(roots))
        freqs = ang * (sr / (2.0 * np.pi))
        # bandwidth filter: remove very wide resonances
        bw = -0.5 * (sr / (2.0 * np.pi)) * np.log(np.abs(roots) + 1e-12)

        good = (freqs >= f_min_hz) & (freqs <= f_max_hz) & (bw < 600.0)
        freqs = np.sort(freqs[good])
        if freqs.size >= 3:
            formant_list.append([float(freqs[0]), float(freqs[1]), float(freqs[2])])

    if len(formant_list) < 3:
        return np.array([np.nan, np.nan, np.nan], dtype=np.float32)
    F = np.array(formant_list, dtype=np.float32)
    return np.nanmedian(F, axis=0).astype(np.float32)


