from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SpeakerSegment:
    speaker_id: str
    start_sec: float
    end_sec: float
    duration_sec: float


@dataclass(frozen=True)
class DiarizationResult:
    num_speakers: int
    speaker_ids: list[str]
    speaker_durations_sec: list[float]
    speaker_time_ratio: list[float]
    segments: list[SpeakerSegment]
    frame_labels: np.ndarray  # (n_frames,) int32, -1 = non-speech


def _kmeans_pp_init(rng: np.random.Generator, X: np.ndarray, k: int) -> np.ndarray:
    n, d = X.shape
    centers = np.zeros((k, d), dtype=np.float32)
    # pick first center uniformly
    i0 = int(rng.integers(0, n))
    centers[0] = X[i0]
    # choose subsequent centers with prob proportional to distance^2
    dist2 = np.sum((X - centers[0]) ** 2, axis=1)
    for c in range(1, k):
        total = float(np.sum(dist2))
        if not np.isfinite(total) or total <= 1e-12:
            centers[c] = X[int(rng.integers(0, n))]
            continue
        probs = dist2 / total
        idx = int(rng.choice(n, p=probs))
        centers[c] = X[idx]
        dist2 = np.minimum(dist2, np.sum((X - centers[c]) ** 2, axis=1))
    return centers


def _kmeans_fit(
    X: np.ndarray,
    k: int,
    *,
    seed: int = 0,
    n_iter: int = 30,
    n_init: int = 3,
) -> tuple[np.ndarray, np.ndarray, float]:
    """
    Minimal k-means (euclidean) with kmeans++ init.
    Returns (labels, centers, inertia).
    """
    if k <= 0:
        raise ValueError("k must be positive")
    n, d = X.shape
    if n == 0:
        return np.zeros((0,), dtype=np.int32), np.zeros((k, d), dtype=np.float32), 0.0
    k = min(k, n)

    best_inertia = float("inf")
    best_labels = None
    best_centers = None

    for j in range(n_init):
        rng = np.random.default_rng(seed + 97 * j)
        centers = _kmeans_pp_init(rng, X, k=k).astype(np.float32, copy=False)

        labels = np.zeros((n,), dtype=np.int32)
        for _ in range(n_iter):
            # assign
            # distances: (n,k)
            # (x-c)^2 = x^2 + c^2 - 2xc
            x2 = np.sum(X * X, axis=1, keepdims=True)  # (n,1)
            c2 = np.sum(centers * centers, axis=1, keepdims=True).T  # (1,k)
            dist = x2 + c2 - 2.0 * (X @ centers.T)  # (n,k)
            new_labels = np.argmin(dist, axis=1).astype(np.int32)
            if np.array_equal(new_labels, labels):
                break
            labels = new_labels

            # update centers
            for ci in range(k):
                m = labels == ci
                if not np.any(m):
                    centers[ci] = X[int(rng.integers(0, n))]
                else:
                    centers[ci] = np.mean(X[m], axis=0)

        # inertia
        inertia = 0.0
        for ci in range(k):
            m = labels == ci
            if np.any(m):
                diff = X[m] - centers[ci]
                inertia += float(np.sum(diff * diff))

        if inertia < best_inertia:
            best_inertia = inertia
            best_labels = labels.copy()
            best_centers = centers.copy()

    assert best_labels is not None and best_centers is not None
    return best_labels, best_centers, float(best_inertia)


def _smooth_labels(labels: np.ndarray, win: int = 5) -> np.ndarray:
    """
    Majority-vote smoothing over a sliding window. -1 stays -1.
    """
    if labels.size == 0:
        return labels.astype(np.int32, copy=True)
    win = int(win)
    if win < 3:
        return labels.astype(np.int32, copy=True)
    half = win // 2
    out = labels.astype(np.int32, copy=True)
    for i in range(labels.size):
        if labels[i] < 0:
            continue
        a = max(0, i - half)
        b = min(labels.size, i + half + 1)
        w = labels[a:b]
        w = w[w >= 0]
        if w.size == 0:
            continue
        vals, counts = np.unique(w, return_counts=True)
        out[i] = int(vals[int(np.argmax(counts))])
    return out


def _merge_short_segments(labels: np.ndarray, min_len: int) -> np.ndarray:
    """
    Merge speaker runs shorter than min_len into nearest neighbor speaker.
    """
    if labels.size == 0 or min_len <= 1:
        return labels.astype(np.int32, copy=True)
    out = labels.astype(np.int32, copy=True)
    n = out.size
    i = 0
    while i < n:
        lab = out[i]
        j = i + 1
        while j < n and out[j] == lab:
            j += 1
        run_len = j - i
        if lab >= 0 and run_len < min_len:
            left = out[i - 1] if i - 1 >= 0 else -1
            right = out[j] if j < n else -1
            # prefer non-speech boundaries? keep speaker if neighbors are -1
            repl = left if left >= 0 else right
            if repl < 0:
                # no good neighbor; keep as is
                i = j
                continue
            out[i:j] = repl
        i = j
    return out


def diarize_mfcc_kmeans(
    mfcc: np.ndarray,
    speech_mask: np.ndarray,
    *,
    hop_sec: float,
    duration_sec: float,
    max_speakers: int = 4,
    num_speakers: int | None = None,
    min_segment_sec: float = 0.40,
    seed: int = 0,
) -> DiarizationResult:
    """
    Very lightweight diarization baseline:
    - Use speech_mask (VAD) to pick frames
    - Cluster MFCCs with k-means
    - Smooth + merge short segments
    - Emit speaker segments on a single channel

    Limitations:
    - No overlap handling (single-label per frame)
    - Sensitive to background periodic sounds (siren) and noise
    - Clusters are anonymous (SPEAKER_0..)
    """
    if mfcc.ndim != 2:
        raise ValueError("mfcc must be (n_frames, n_mfcc)")
    n_frames = mfcc.shape[0]
    if speech_mask.shape[0] != n_frames:
        raise ValueError("speech_mask length must match mfcc frames")
    hop_sec = float(hop_sec)
    if hop_sec <= 0:
        raise ValueError("hop_sec must be positive")

    labels_full = np.full((n_frames,), -1, dtype=np.int32)
    idx = np.where(speech_mask.astype(bool))[0]
    if idx.size < 50:
        # too little speech -> treat as single speaker
        speaker_ids = ["SPEAKER_0"]
        segs: list[SpeakerSegment] = []
        # optionally produce one segment spanning all speech
        if idx.size:
            start = float(idx[0] * hop_sec)
            end = float((idx[-1] + 1) * hop_sec)
            end = min(end, float(duration_sec))
            segs.append(SpeakerSegment("SPEAKER_0", start, end, max(0.0, end - start)))
            labels_full[idx] = 0
        dur = float(sum(s.duration_sec for s in segs))
        ratios = [dur / max(float(duration_sec), 1e-9)]
        return DiarizationResult(
            num_speakers=1,
            speaker_ids=speaker_ids,
            speaker_durations_sec=[dur],
            speaker_time_ratio=ratios,
            segments=segs,
            frame_labels=labels_full,
        )

    X = mfcc[idx].astype(np.float32, copy=False)
    # standardize
    mu = np.mean(X, axis=0)
    sig = np.std(X, axis=0) + 1e-6
    Xn = (X - mu) / sig

    # choose k
    if num_speakers is not None:
        k = max(1, int(num_speakers))
    else:
        k_max = max(1, int(max_speakers))
        k_max = min(k_max, 6, Xn.shape[0])
        # penalized inertia (smaller is better)
        best_k = 1
        best_score = float("inf")
        for kk in range(1, k_max + 1):
            lab, ctr, inertia = _kmeans_fit(Xn, kk, seed=seed, n_iter=25, n_init=3)
            score = (inertia / max(1, Xn.shape[0])) + 0.12 * float(kk)  # penalty discourages over-splitting
            if score < best_score:
                best_score = score
                best_k = kk
        k = best_k

    lab, ctr, inertia = _kmeans_fit(Xn, k, seed=seed, n_iter=30, n_init=4)
    labels_full[idx] = lab

    # smooth + merge short runs
    labels_full = _smooth_labels(labels_full, win=5)
    min_len = int(round(float(min_segment_sec) / hop_sec))
    min_len = max(2, min_len)
    labels_full = _merge_short_segments(labels_full, min_len=min_len)

    # compute per-speaker durations and relabel by descending time
    durations = []
    for s in range(k):
        durations.append(float(np.sum(labels_full == s) * hop_sec))
    order = np.argsort(-np.array(durations, dtype=np.float32))
    remap = {int(old): int(new) for new, old in enumerate(order.tolist())}
    remapped = labels_full.copy()
    for old, new in remap.items():
        remapped[labels_full == old] = new
    labels_full = remapped

    speaker_ids = [f"SPEAKER_{i}" for i in range(k)]
    speaker_durations = [float(np.sum(labels_full == i) * hop_sec) for i in range(k)]
    speaker_ratios = [d / max(float(duration_sec), 1e-9) for d in speaker_durations]

    # segments (speaker runs only, ignore -1)
    segs: list[SpeakerSegment] = []
    i = 0
    while i < n_frames:
        lab_i = int(labels_full[i])
        j = i + 1
        while j < n_frames and int(labels_full[j]) == lab_i:
            j += 1
        if lab_i >= 0:
            start = float(i * hop_sec)
            end = float(j * hop_sec)
            end = min(end, float(duration_sec))
            dur = max(0.0, end - start)
            if dur > 0:
                segs.append(SpeakerSegment(speaker_ids[lab_i], start, end, dur))
        i = j

    return DiarizationResult(
        num_speakers=k,
        speaker_ids=speaker_ids,
        speaker_durations_sec=speaker_durations,
        speaker_time_ratio=speaker_ratios,
        segments=segs,
        frame_labels=labels_full,
    )


