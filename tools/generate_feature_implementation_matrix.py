#!/usr/bin/env python3
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from voice_audio.utils.feature_nesting import flatten_feature_row_v2


RE_IDENT = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z0-9_]+)*$")

_ALLOW_SHORT_FEATURES = {
    # Common short feature names used in docs/canonicalization
    "hnr",
    "nhr",
    "tempo",
    "flux",
    "flatness",
    "bandwidth",
    "jitter",
    "shimmer",
}


def _looks_like_feature_name(name: str) -> bool:
    """
    Reduce false positives when scanning markdown prose.
    We only accept:
    - identifier-like tokens
    - primarily snake_case (lowercase) OR known short allowlist
    - contains '_' or '.' (or is allowlisted)
    """
    name = name.strip()
    if not name or not RE_IDENT.match(name):
        return False
    if name in _ALLOW_SHORT_FEATURES:
        return True
    # Keep resource_estimation.ambulance_units_needed, etc.
    if "." in name:
        return name.lower() == name
    # Most features in docs are snake_case; enforce lower to avoid capturing "Adds", "Aliases", etc.
    if "_" in name:
        return name.lower() == name
    return False


def _is_nan(x: object) -> bool:
    try:
        return isinstance(x, float) and math.isnan(x)
    except Exception:
        return False


def _is_effectively_null(v: object) -> bool:
    return v is None or _is_nan(v)


def _read_jsonish_lines(p: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not p.exists():
        return rows
    txt = p.read_text(encoding="utf-8", errors="replace").strip()
    if not txt:
        return rows
    # First try: parse as normal JSON (works for minified *and* pretty-printed JSON).
    # If it parses into a dict => treat as a single row.
    # If it parses into a list[dict] => treat as multiple rows.
    try:
        obj = json.loads(txt)
        if isinstance(obj, dict):
            rows.append(obj)
            return rows
        if isinstance(obj, list) and all(isinstance(x, dict) for x in obj):
            rows.extend(obj)
            return rows
    except Exception:
        pass

    # Fallback: treat as JSONL.
    for ln in txt.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        rows.append(json.loads(ln))
    return rows


@dataclass(frozen=True)
class SampleKeyStats:
    present_count: int
    populated_count: int


def _collect_sample_key_stats(sample_files: list[Path]) -> tuple[dict[str, SampleKeyStats], dict[str, set[str]]]:
    """
    Returns:
      - per_key stats: present_count (across all rows), populated_count (non-null/non-NaN)
      - per_key evidence: key -> set of sample file basenames where key appears (present)
    """
    present: dict[str, int] = {}
    populated: dict[str, int] = {}
    evidence: dict[str, set[str]] = {}
    for f in sample_files:
        rows = _read_jsonish_lines(f)
        for r in rows:
            if isinstance(r, dict) and r.get("schema_version") == 2:
                r = flatten_feature_row_v2(r)
            for k, v in r.items():
                present[k] = present.get(k, 0) + 1
                if not _is_effectively_null(v):
                    populated[k] = populated.get(k, 0) + 1
                evidence.setdefault(k, set()).add(f.name)
    stats: dict[str, SampleKeyStats] = {}
    for k in set(present.keys()) | set(populated.keys()):
        stats[k] = SampleKeyStats(present_count=present.get(k, 0), populated_count=populated.get(k, 0))
    return stats, evidence


def _read_json(p: Path) -> object:
    if not p.exists():
        return None
    txt = p.read_text(encoding="utf-8", errors="replace").strip()
    if not txt:
        return None
    return json.loads(txt)


def _collect_interpreted_key_stats(
    interpreted_files: list[Path],
) -> tuple[set[str], dict[str, SampleKeyStats], dict[str, set[str]]]:
    """
    Interpreted outputs are stored as JSON arrays of Finding-like dicts:
      [{"key": "...", "severity": "...", "title": "...", "evidence": {...}, "interpretation": "..."}]

    We track:
      - finding keys (e.g., "triage.urgency")
      - evidence keys within each finding (e.g., "urgency_level", "stress_score_0_1")
    """
    present: dict[str, int] = {}
    populated: dict[str, int] = {}
    evidence: dict[str, set[str]] = {}
    all_keys: set[str] = set()

    for f in interpreted_files:
        payload = _read_json(f)
        if not isinstance(payload, list):
            continue
        for item in payload:
            if not isinstance(item, dict):
                continue
            fk = item.get("key")
            if isinstance(fk, str) and _looks_like_feature_name(fk):
                all_keys.add(fk)
                present[fk] = present.get(fk, 0) + 1
                populated[fk] = populated.get(fk, 0) + 1
                evidence.setdefault(fk, set()).add(f.name)

            ev = item.get("evidence")
            if isinstance(ev, dict):
                for k, v in ev.items():
                    if not isinstance(k, str):
                        continue
                    if not _looks_like_feature_name(k):
                        continue
                    all_keys.add(k)
                    present[k] = present.get(k, 0) + 1
                    if not _is_effectively_null(v):
                        populated[k] = populated.get(k, 0) + 1
                    evidence.setdefault(k, set()).add(f.name)

    stats: dict[str, SampleKeyStats] = {}
    for k in set(present.keys()) | set(populated.keys()):
        stats[k] = SampleKeyStats(present_count=present.get(k, 0), populated_count=populated.get(k, 0))
    return all_keys, stats, evidence


def _extract_idents_from_text(s: str) -> set[str]:
    out: set[str] = set()
    for tok in re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z0-9_]+)*", s):
        if RE_IDENT.match(tok):
            out.add(tok)
    return out


def _expand_ranges(tokens: Iterable[str]) -> set[str]:
    """
    Expand a small set of known doc range shorthands into explicit feature keys.
    """
    out: set[str] = set()
    for t in tokens:
        out.add(t)

        # Common patterns from docs
        if t == "mfcc_1…mfcc_13" or t == "mfcc_1..mfcc_13":
            out.update({f"mfcc_{i}" for i in range(1, 14)})
        if t == "mfcc_1…mfcc_13_mean" or t == "mfcc_1..mfcc_13_mean":
            out.update({f"mfcc_{i}_mean" for i in range(1, 14)})
        if t == "mfcc_1…mfcc_13_std" or t == "mfcc_1..mfcc_13_std":
            out.update({f"mfcc_{i}_std" for i in range(1, 14)})

        if t.startswith("mfcc_") and t.endswith("…mfcc_13"):
            # leave as-is; handled above
            pass

        # Mel bands 1..8
        m = re.match(r"^mel_band_(\d+)\.\.(\d+)_db_(mean|std|min|max)$", t)
        if m:
            a = int(m.group(1))
            b = int(m.group(2))
            stat = m.group(3)
            out.update({f"mel_band_{i}_db_{stat}" for i in range(a, b + 1)})

        # Spectral contrast bands 1..6
        m2 = re.match(r"^spectral_contrast_(\d+)\.\.(\d+)_(mean|std|min|max)$", t)
        if m2:
            a = int(m2.group(1))
            b = int(m2.group(2))
            stat = m2.group(3)
            out.update({f"spectral_contrast_{i}_{stat}" for i in range(a, b + 1)})

    return out


def extract_doc_features(unique_catalog_md: Path) -> set[str]:
    """
    Conservative parser:
    - Collects backticked identifiers
    - Collects bold-bullet identifiers like "- **call_id**"
    - Collects plain bullet identifiers like "- call_id"
    - Attempts expansion for a few known range shorthands
    """
    text = unique_catalog_md.read_text(encoding="utf-8", errors="replace")
    out: set[str] = set()

    # Backticked identifiers
    for tok in re.findall(r"`([^`]+)`", text):
        tok = tok.strip()
        if _looks_like_feature_name(tok):
            out.add(tok)

    # Bold bullet items: "- **name**"
    for m in re.finditer(r"^\s*-\s+\*\*([^*]+)\*\*", text, flags=re.MULTILINE):
        name = m.group(1).strip()
        # Strip any "name (aliases: ...)" pattern
        name = name.split(" ", 1)[0].strip()
        if _looks_like_feature_name(name):
            out.add(name)

    # Plain bullet items: "- name" (avoid picking up prose by requiring identifier-like)
    for m in re.finditer(r"^\s*-\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z0-9_]+)*)\s*$", text, flags=re.MULTILINE):
        name = m.group(1).strip()
        if _looks_like_feature_name(name):
            out.add(name)

    # Range phrases like "mfcc_1 … mfcc_13"
    for m in re.finditer(r"(mfcc_1)\s*[.…]{1,3}\s*(mfcc_13)", text):
        out.add("mfcc_1..mfcc_13")

    # Schema line that lists mfcc_1, mfcc_2, ... mfcc_13
    if "mfcc_1, mfcc_2" in text:
        out.update({f"mfcc_{i}" for i in range(1, 14)})

    return _expand_ranges(out)


@dataclass(frozen=True)
class SegTag:
    implementation: str | None
    gpu: str | None
    training: str | None
    notes: str | None


@dataclass(frozen=True)
class SourceHits:
    """
    Repo-wide mapping from feature key -> {producer files, consumer files}.
    - Producer: file assigns/emits the key (heuristic patterns like out["k"] = ...)
    - Consumer: file reads/uses the key (features.get("k"), etc.)
    """

    producers: dict[str, set[str]]
    consumers: dict[str, set[str]]


def extract_segmentation_tags(seg_md: Path) -> dict[str, SegTag]:
    """
    Parses markdown tables in some_more_features_ml_segmentation.md.
    Rows look like:
      | snr_db | Non‑ML | No | None | ... |
    We store only per-feature tags and keep the rest as notes.
    """
    text = seg_md.read_text(encoding="utf-8", errors="replace")
    tags: dict[str, SegTag] = {}
    for ln in text.splitlines():
        ln = ln.strip()
        if not (ln.startswith("|") and ln.endswith("|")):
            continue
        cols = [c.strip() for c in ln.strip("|").split("|")]
        if len(cols) < 4:
            continue
        if cols[0].lower() == "feature":
            continue
        feat_cell = cols[0]
        impl = cols[1] if cols[1] else None
        gpu = cols[2] if cols[2] else None
        training = cols[3] if cols[3] else None
        notes = None
        if len(cols) >= 5:
            notes = cols[4] if cols[4] else None

        # Split feature cell on separators and keep identifier-ish tokens
        raw_feats: set[str] = set()
        # Split on common separators. Avoid regex capture groups so re.split never yields None.
        for part in re.split(r"[/,()]", str(feat_cell)):
            if part is None:
                continue
            part = part.strip()
            if not part:
                continue
            # handle suffix wildcards like mfcc_* by storing as-is (not expanded)
            if part.endswith("*") and RE_IDENT.match(part[:-1] + "x"):
                raw_feats.add(part)
                continue
            if RE_IDENT.match(part):
                raw_feats.add(part)
            else:
                raw_feats.update(_extract_idents_from_text(part))

        for f in raw_feats:
            # keep first tag if duplicates appear; we prefer earlier explicit entries
            if f not in tags:
                tags[f] = SegTag(implementation=impl, gpu=gpu, training=training, notes=notes)
    return tags


def _is_upstream_metadata_feature(name: str) -> bool:
    """
    Heuristic: features that look like ingest/DB metadata rather than audio-derived.
    """
    metadata_prefixes = (
        "call_",
        "psap_",
        "dispatcher_",
        "received_",
        "ingestion_",
        "_bronze_",
        "_silver_",
        "_gold_",
        "s3_",
        "file_",
        "audio_file_",
        "chunk_",
        "segment_id",
        "event_id",
        "redaction_id",
        "dataset_",
        "training_",
        "classification_",
        "reporting_",
    )
    if name in {"call_id", "psap_id", "data_source", "caller_phone_hash"}:
        return True
    return name.startswith(metadata_prefixes)


def _md_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("|", "\\|")


def _md_join_backticked(items: Iterable[str], sep: str = "<br>") -> str:
    xs = [x for x in items if x]
    if not xs:
        return ""
    return sep.join(f"`{_md_escape(x)}`" for x in xs)


def _scan_repo_feature_sources(repo_root: Path) -> SourceHits:
    """
    Scan all *.py files in the repo and collect feature-key mentions.

    This is intentionally heuristic (string keys used in dict-like access).
    It aims to answer: "which feature is present in which .py file", repo-wide.
    """
    # Producer patterns
    re_out_assign = re.compile(r"""\bout\[\s*["']([^"']+)["']\s*\]\s*=""")
    re_dict_key = re.compile(r"""["']([^"']+)["']\s*:\s*""")  # used sparingly; filtered by _looks_like_feature_name
    # Consumer patterns
    re_features_get = re.compile(r"""\bfeatures\.get\(\s*["']([^"']+)["']""")
    re_features_index = re.compile(r"""\bfeatures\[\s*["']([^"']+)["']\s*\]""")
    re_out_get = re.compile(r"""\bout\.get\(\s*["']([^"']+)["']""")
    # Spec patterns
    re_featuredef_named = re.compile(r"""FeatureDef\([^)]*?\bname\s*=\s*["']([^"']+)["']""")
    re_featuredef_positional = re.compile(r"""FeatureDef\(\s*["']([^"']+)["']""")
    # Interpreter patterns: Finding(key="triage.urgency", ...)
    re_finding_key = re.compile(r"""\bFinding\(\s*[^)]*?\bkey\s*=\s*["']([^"']+)["']""")

    producers: dict[str, set[str]] = {}
    consumers: dict[str, set[str]] = {}

    for py in sorted(repo_root.rglob("*.py")):
        # Skip caches/venv-like dirs if present
        if any(part in {"__pycache__", ".venv", ".venv311", "venv", ".tox"} for part in py.parts):
            continue
        try:
            text = py.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue

        rel = str(py.relative_to(repo_root)).replace("\\", "/")

        # Producers: out["k"] = ...
        for k in re_out_assign.findall(text):
            if _looks_like_feature_name(k):
                producers.setdefault(k, set()).add(rel)

        # Consumers: features.get("k"), features["k"], out.get("k")
        for k in re_features_get.findall(text):
            if _looks_like_feature_name(k):
                consumers.setdefault(k, set()).add(rel)
        for k in re_features_index.findall(text):
            if _looks_like_feature_name(k):
                consumers.setdefault(k, set()).add(rel)
        for k in re_out_get.findall(text):
            if _looks_like_feature_name(k):
                consumers.setdefault(k, set()).add(rel)

        # Spec: FeatureDef(...)
        for k in re_featuredef_named.findall(text):
            if _looks_like_feature_name(k):
                producers.setdefault(k, set()).add(rel)
        for k in re_featuredef_positional.findall(text):
            if _looks_like_feature_name(k):
                producers.setdefault(k, set()).add(rel)

        # Interpreter: Finding(key="...")
        for k in re_finding_key.findall(text):
            if _looks_like_feature_name(k):
                producers.setdefault(k, set()).add(rel)

        # Conservative dict-literal scan: only treat identifier-like strings as features.
        # This helps catch producers that emit dicts without using out["..."] syntax.
        for k in re_dict_key.findall(text):
            if _looks_like_feature_name(k):
                # dict keys can be producer or consumer; mark as consumer unless already a producer in that file
                if k in producers and rel in producers[k]:
                    continue
                consumers.setdefault(k, set()).add(rel)

    return SourceHits(producers=producers, consumers=consumers)


@dataclass(frozen=True)
class Row:
    feature: str
    doc_tag_impl: str | None
    doc_tag_gpu: str | None
    doc_tag_training: str | None
    doc_ml_category: str
    intended_component: str
    repo_category: str
    status: str
    code_mapping: str
    repo_py_files: str
    evidence: str
    notes: str


def _derive_ml_category(impl: str | None, gpu: str | None, training: str | None) -> str:
    if not impl:
        return ""
    impl_l = impl.lower()
    if "non" in impl_l:
        return "Non-ML"
    if "mixed" in impl_l:
        return "Mixed/Depends"
    if "ml" not in impl_l:
        return ""

    train_kind = "unspecified"
    if training:
        tr = training.lower()
        if "pre-trained" in tr or "pretrained" in tr or "none (pre-trained ok)" in tr:
            train_kind = "pretrained"
        elif "required (custom)" in tr or "custom" in tr:
            train_kind = "custom"
        elif "optional fine-tune" in tr:
            train_kind = "pretrained"

    hw = "CPU/GPU"
    if gpu:
        g = gpu.strip().lower()
        if g.startswith("y"):
            hw = "GPU"
        elif g.startswith("n"):
            hw = "CPU"
    return f"ML-{train_kind}-{hw}"


def _repo_category_for_key(k: str) -> str:
    if k.startswith("pyannote_diarization_"):
        return "ML-pretrained-CPU/GPU (runtime)"
    if k.startswith("diarization_"):
        return "Non-ML (baseline diarization)"
    if "." in k:
        prefix = k.split(".", 1)[0].lower()
        if prefix in {
            "triage",
            "meta",
            "diarization",
            "basic",
            "background",
            "environment",
            "quality",
            "timing",
            "affect",
            "semantics",
            "scene",
            "spectral",
            "pitch",
            "voice_quality",
        }:
            return "Interpreter (rules)"
    return "Non-ML (DSP/rules)"


def _guess_intended_component(feature: str, doc_ml_category: str) -> str:
    """
    Only used when the feature isn't observed in repo outputs; conservative heuristic:
    - Audio-derived measurements (DSP/ML inference) belong to Extractor
    - Higher-level routing/labels/summaries belong to Interpreter
    """
    if _is_upstream_metadata_feature(feature):
        return "Upstream/DB layer"

    f = feature.lower()

    if "." in feature:
        prefix = f.split(".", 1)[0]
        if prefix in {
            "triage",
            "meta",
            "diarization",
            "basic",
            "background",
            "environment",
            "quality",
            "timing",
            "affect",
            "semantics",
            "scene",
            "spectral",
            "pitch",
            "voice_quality",
        }:
            return "Interpreter"

    if doc_ml_category.startswith("ML-") or doc_ml_category == "Non-ML":
        return "Extractor"

    if f.endswith(("_score", "_level", "_category", "_label")):
        return "Interpreter"
    if any(
        kw in f
        for kw in (
            "urgency",
            "triage",
            "risk",
            "recommend",
            "recommended",
            "assessment",
            "priority",
            "emotion",
            "sentiment",
            "stress",
            "intent",
            "deception",
            "summary",
            "trend",
        )
    ):
        return "Interpreter"

    return "Extractor"


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]

    unique_catalog = repo_root / "docs" / "archive" / "some_more_features" / "some_more_features_unique_catalog.md"
    seg_md = repo_root / "docs" / "archive" / "some_more_features" / "some_more_features_ml_segmentation.md"

    # Samples used as evidence of current outputs
    extracted_sample_files = [
        repo_root / "data" / "samples" / "misc" / "extracted" / "non_ml_features.jsonl",
        repo_root / "data" / "samples" / "911_multi_scenario_180s" / "extracted" / "features.json",
        repo_root / "data" / "samples" / "911_multi_scenario_180s" / "extracted" / "features.jsonl",
        repo_root / "data" / "samples" / "911_multi_scenario_180s" / "extracted" / "features_diar.jsonl",
        repo_root / "data" / "samples" / "911_multi_scenario_180s" / "extracted" / "features_smoke.jsonl",
    ]
    interpreted_sample_files = [
        repo_root / "data" / "samples" / "911_multi_scenario_180s" / "interpreted" / "findings.json",
        repo_root / "data" / "samples" / "911_multi_scenario_180s" / "interpreted" / "findings_diar.json",
        repo_root / "data" / "samples" / "911_multi_scenario_180s" / "interpreted" / "findings_smoke.json",
    ]

    extractor_sample_stats, extractor_sample_evidence = _collect_sample_key_stats(extracted_sample_files)
    extractor_sample_keys = set(extractor_sample_stats.keys())

    interpreter_keys, interpreter_sample_stats, interpreter_sample_evidence = _collect_interpreted_key_stats(
        interpreted_sample_files
    )

    # Code-defined non-ML keys from spec (does not require heavy deps)
    spec_keys: set[str] = set()
    try:
        from voice_audio.spec.feature_spec import non_ml_feature_defs  # type: ignore

        for d in non_ml_feature_defs():
            # Some "meta" definitions use slashes or descriptive names; keep only identifier-like.
            if RE_IDENT.match(d.name):
                spec_keys.add(d.name)
    except Exception:
        # If import fails for any reason, we still have sample keys as evidence-backed set.
        spec_keys = set()

    # Repo outputs
    extractor_keys = set(extractor_sample_keys) | set(spec_keys)
    interpreter_output_keys = set(interpreter_keys)
    repo_output_keys = set(extractor_keys) | set(interpreter_output_keys)

    # Doc feature universe (from the unique catalog)
    doc_features = extract_doc_features(unique_catalog)

    # Doc segmentation tags
    seg_tags = extract_segmentation_tags(seg_md)

    # Repo-wide: map feature key -> which .py file(s) contain/emit it
    src_hits = _scan_repo_feature_sources(repo_root)

    # Partial/alias mappings between doc names and code keys (evidence-backed / in-repo naming)
    partial_map: dict[str, list[str]] = {
        # doc -> code
        "snr_db": ["snr_db_est"],
        "snr_mean_db": ["snr_db_est"],
        "snr_min_db": ["snr_db_est"],
        "clipping_percentage": ["clipping_ratio"],
        "frequency_bandwidth": ["bandwidth"],
        "dynamic_range": ["dynamic_range_p95_p05"],
        "file_path": ["path"],
        "audio_file_path": ["path"],
        "s3_file_path": ["path"],
        "dropout_frames": [],
        "dropout_frames_count": [],
        "spectral_centroid": ["spectral_centroid_hz_mean", "spectral_centroid_mean"],
        "spectral_rolloff": ["spectral_rolloff_hz_mean", "spectral_rolloff_mean"],
        "spectral_bandwidth": ["spectral_bandwidth_hz_mean", "bandwidth"],
        "zero_crossing_rate": ["zero_crossing_rate_mean"],
        "energy_rms": ["rms_mean"],
        "energy_mean_db": ["energy_mean"],
        "energy_std_db": ["energy_std"],
        "energy_min_db": ["energy_min"],
        "energy_max_db": ["energy_max"],
        "pitch_variance": ["pitch_hz_std", "pitch_std"],
        "pitch_mean_hz": ["pitch_hz_mean"],
        "pitch_std_hz": ["pitch_hz_std"],
        "pitch_min_hz": ["pitch_hz_min"],
        "pitch_max_hz": ["pitch_hz_max"],
        "pitch_confidence": ["voiced_prob_mean"],
        "vad_probability": ["voice_activity_ratio"],  # heuristic proxy only (not ML VAD)
        "voice_probability": ["voiced_prob_mean"],  # heuristic proxy only
        "call_duration_seconds": ["duration_sec"],
        "total_silence_duration": ["silence_duration_ratio", "duration_sec"],
        "total_silence_seconds": ["silence_duration_ratio", "duration_sec"],
        "silence_percentage": ["silence_duration_ratio"],
        # diarization schema vs this repo outputs
        "speaker_label": ["diarization_segments", "pyannote_diarization_segments"],
        "speaker_confidence": [],
        "speaker_change": [],
        # “speaker_0_duration_seconds” style fields can be derived from arrays:
        "speaker_0_duration_seconds": ["diarization_speaker_durations_sec", "pyannote_diarization_speaker_durations_sec"],
        "speaker_1_duration_seconds": ["diarization_speaker_durations_sec", "pyannote_diarization_speaker_durations_sec"],
        "speaker_0_percentage": ["diarization_speaker_time_ratio", "pyannote_diarization_speaker_time_ratio"],
        "speaker_1_percentage": ["diarization_speaker_time_ratio", "pyannote_diarization_speaker_time_ratio"],
        # transcript fields are not produced today
        "transcript_text": [],
        "transcript_confidence": [],
    }

    rows: list[Row] = []
    for f in sorted(doc_features, key=lambda x: x.lower()):
        tag = seg_tags.get(f)
        doc_impl = tag.implementation if tag else None
        doc_gpu = tag.gpu if tag else None
        doc_training = tag.training if tag else None
        doc_ml_cat = _derive_ml_category(doc_impl, doc_gpu, doc_training)

        producers = sorted(src_hits.producers.get(f, set()))
        consumers = sorted(src_hits.consumers.get(f, set()))
        repo_files_cell = ""
        if producers or consumers:
            parts: list[str] = []
            if producers:
                parts.append("producers: " + _md_join_backticked(producers, sep=", "))
            if consumers:
                parts.append("consumers: " + _md_join_backticked(consumers, sep=", "))
            repo_files_cell = "<br>".join(parts)

        if f in extractor_keys:
            st = extractor_sample_stats.get(f)
            if st and st.populated_count > 0:
                status = "Implemented in extractor (populated)"
            elif st and st.present_count > 0:
                status = "Implemented in extractor (present; null/disabled in samples)"
            else:
                status = "Implemented in extractor (code-defined; not observed in samples)"
            ev_files = ", ".join(sorted(extractor_sample_evidence.get(f, set())))
            evidence = f"extracted samples: {ev_files}" if ev_files else "code/spec"
            rows.append(
                Row(
                    feature=f,
                    doc_tag_impl=doc_impl,
                    doc_tag_gpu=doc_gpu,
                    doc_tag_training=doc_training,
                    doc_ml_category=doc_ml_cat,
                    intended_component="Extractor",
                    repo_category=_repo_category_for_key(f),
                    status=status,
                    code_mapping=f,
                    repo_py_files=repo_files_cell,
                    evidence=evidence,
                    notes=(tag.notes if tag and tag.notes else ""),
                )
            )
            continue

        if f in interpreter_output_keys:
            st = interpreter_sample_stats.get(f)
            if st and st.populated_count > 0:
                status = "Implemented in interpreter (populated)"
            elif st and st.present_count > 0:
                status = "Implemented in interpreter (present; null/disabled in samples)"
            else:
                status = "Implemented in interpreter (observed)"
            ev_files = ", ".join(sorted(interpreter_sample_evidence.get(f, set())))
            evidence = f"interpreted samples: {ev_files}" if ev_files else "interpreted samples"
            rows.append(
                Row(
                    feature=f,
                    doc_tag_impl=doc_impl,
                    doc_tag_gpu=doc_gpu,
                    doc_tag_training=doc_training,
                    doc_ml_category=doc_ml_cat,
                    intended_component="Interpreter",
                    repo_category=_repo_category_for_key(f),
                    status=status,
                    code_mapping=f,
                    repo_py_files=repo_files_cell,
                    evidence=evidence,
                    notes=(tag.notes if tag and tag.notes else ""),
                )
            )
            continue

        # Partial mapping?
        mapped = partial_map.get(f)
        if mapped:
            present = [m for m in mapped if m in repo_output_keys]
            if present:
                # If mapped keys exist, treat as partial (naming/structure mismatch)
                ev_parts: list[str] = []
                for mk in present:
                    if mk in extractor_keys:
                        ev_files = ", ".join(sorted(extractor_sample_evidence.get(mk, set())))
                        ev_parts.append(f"{mk} in extracted:{ev_files}" if ev_files else f"{mk} (code/spec)")
                    elif mk in interpreter_output_keys:
                        ev_files = ", ".join(sorted(interpreter_sample_evidence.get(mk, set())))
                        ev_parts.append(f"{mk} in interpreted:{ev_files}" if ev_files else f"{mk} (interpreted samples)")
                    else:
                        ev_parts.append(f"{mk} (unknown)")

                mapped_files: set[str] = set()
                for mk in present:
                    mapped_files |= src_hits.producers.get(mk, set())
                    mapped_files |= src_hits.consumers.get(mk, set())
                mapped_files_cell = repo_files_cell
                if mapped_files:
                    mapped_files_cell = (repo_files_cell + "<br>" if repo_files_cell else "") + "mapped-from: " + _md_join_backticked(sorted(mapped_files), sep=", ")

                rows.append(
                    Row(
                        feature=f,
                        doc_tag_impl=doc_impl,
                        doc_tag_gpu=doc_gpu,
                        doc_tag_training=doc_training,
                        doc_ml_category=doc_ml_cat,
                        intended_component=("Interpreter" if all(mk in interpreter_output_keys for mk in present) else "Extractor"),
                        repo_category="Derived (not directly emitted)",
                        status="Partially implemented (mapping/derivation needed)",
                        code_mapping=", ".join(present),
                        repo_py_files=mapped_files_cell,
                        evidence="; ".join(ev_parts),
                        notes=(tag.notes if tag and tag.notes else ""),
                    )
                )
                continue

        if _is_upstream_metadata_feature(f):
            rows.append(
                Row(
                    feature=f,
                    doc_tag_impl=doc_impl,
                    doc_tag_gpu=doc_gpu,
                    doc_tag_training=doc_training,
                    doc_ml_category=doc_ml_cat,
                    intended_component="Upstream/DB layer",
                    repo_category="Upstream",
                    status="Raw-only / upstream metadata (not produced here)",
                    code_mapping="(expected from ingestion/CTI/DB layer)",
                    repo_py_files=repo_files_cell,
                    evidence="docs: schema/table fields; not in extractor outputs",
                    notes=(tag.notes if tag and tag.notes else ""),
                )
            )
            continue

        rows.append(
            Row(
                feature=f,
                doc_tag_impl=doc_impl,
                doc_tag_gpu=doc_gpu,
                doc_tag_training=doc_training,
                doc_ml_category=doc_ml_cat,
                intended_component=_guess_intended_component(f, doc_ml_cat),
                repo_category="Not implemented",
                status="Not implemented in this repo",
                code_mapping="",
                repo_py_files=repo_files_cell,
                evidence="not found in samples/spec outputs",
                notes=(tag.notes if tag and tag.notes else ""),
            )
        )

    # Code-only keys not in docs
    code_only = sorted(repo_output_keys - doc_features, key=lambda x: x.lower())

    # Summary counts
    def count_by_status(wanted_prefix: str) -> int:
        return sum(1 for r in rows if r.status.startswith(wanted_prefix))

    status_counts: dict[str, int] = {}
    for r in rows:
        status_counts[r.status] = status_counts.get(r.status, 0) + 1

    out_path = repo_root / "docs" / "feature_implementation_matrix.md"
    out_lines: list[str] = []
    out_lines.append("## Feature Implementation Matrix (Docs vs Code)")
    out_lines.append("")
    out_lines.append("This file maps **documented features** (from `some_more_features_unique_catalog.md` + `some_more_features_ml_segmentation.md` + `some_more_features.md`) to their **actual implementation status** in this repo, using evidence from:")
    out_lines.append("")
    out_lines.append("- `voice_audio/spec/feature_spec.py` (declared non-ML outputs)")
    out_lines.append("- sample extracted outputs under `data/samples/**/extracted/*.json*` (what the extractor produces)")
    out_lines.append("- sample interpreted outputs under `data/samples/**/interpreted/findings*.json` (what the interpreter produces)")
    out_lines.append("")
    out_lines.append("### Status legend")
    out_lines.append("")
    out_lines.append("- **Implemented in extractor (...)**: produced by extraction stage (WAV → features).")
    out_lines.append("- **Implemented in interpreter (...)**: produced by interpretation stage (features → findings/evidence).")
    out_lines.append("- **Partially implemented (mapping/derivation needed)**: similar signal exists but naming/shape differs (e.g., per-speaker arrays vs `speaker_0_*` fields).")
    out_lines.append("- **Raw-only / upstream metadata**: expected from ingestion/DB layers, not computed from WAV by this repo.")
    out_lines.append("- **Not implemented**: not produced by this repo and not seen in samples/spec outputs.")
    out_lines.append("")
    out_lines.append("### Summary counts")
    out_lines.append("")
    out_lines.append("| Status | Count |")
    out_lines.append("|---|---:|")
    for k in sorted(status_counts.keys()):
        out_lines.append(f"| {_md_escape(k)} | {status_counts[k]} |")
    out_lines.append("")
    out_lines.append("### Docs → Code mapping table")
    out_lines.append("")
    out_lines.append("| Feature (doc) | Doc ML category | Intended component | Repo category | Doc tag: impl | Doc tag: GPU | Doc tag: training | Status in repo | Code key(s) / mapping | Repo .py files (whole repo scan) | Evidence | Notes |")
    out_lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        out_lines.append(
            "| "
            + " | ".join(
                [
                    f"`{_md_escape(r.feature)}`",
                    _md_escape(r.doc_ml_category),
                    _md_escape(r.intended_component),
                    _md_escape(r.repo_category),
                    _md_escape(r.doc_tag_impl or ""),
                    _md_escape(r.doc_tag_gpu or ""),
                    _md_escape(r.doc_tag_training or ""),
                    _md_escape(r.status),
                    _md_escape(r.code_mapping),
                    (r.repo_py_files or ""),
                    _md_escape(r.evidence),
                    _md_escape(r.notes or ""),
                ]
            )
            + " |"
        )
    out_lines.append("")
    out_lines.append("### Implemented in code but not present in docs")
    out_lines.append("")
    out_lines.append("These keys are **produced by the repo** (extractor or interpreter) but are **not explicitly listed** in `some_more_features_unique_catalog.md`:")
    out_lines.append("")
    out_lines.append("| Code key | Repo category | Evidence |")
    out_lines.append("|---|---|---|")
    for k in code_only:
        if k in extractor_keys:
            ev_files = ", ".join(sorted(extractor_sample_evidence.get(k, set())))
            ev = f"extracted samples: {ev_files}" if ev_files else "code/spec"
        elif k in interpreter_output_keys:
            ev_files = ", ".join(sorted(interpreter_sample_evidence.get(k, set())))
            ev = f"interpreted samples: {ev_files}" if ev_files else "interpreted samples"
        else:
            ev = "unknown"
        # Add file references (any producer/consumer hits)
        files = sorted((src_hits.producers.get(k, set()) | src_hits.consumers.get(k, set())))
        if files:
            ev = ev + f"; py: {', '.join(files)}"
        out_lines.append(f"| `{_md_escape(k)}` | {_md_escape(_repo_category_for_key(k))} | {_md_escape(ev)} |")
    out_lines.append("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} with {len(rows)} doc features and {len(code_only)} code-only keys.")


if __name__ == "__main__":
    main()


