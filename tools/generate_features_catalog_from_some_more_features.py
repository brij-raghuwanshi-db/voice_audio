from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Item:
    name: str
    sources: tuple[str, ...]
    details: tuple[str, ...]


def _slug(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^a-z0-9\s\-_`]+", "", s)
    s = s.replace("`", "")
    s = re.sub(r"\s+", "-", s)
    return s


def _extract_block(lines: list[str], start_pat: str, end_pat: str | None = None) -> list[str]:
    out: list[str] = []
    started = False
    sp = re.compile(start_pat)
    ep = re.compile(end_pat) if end_pat else None
    for ln in lines:
        if not started and sp.search(ln):
            started = True
        elif started and ep and ep.search(ln):
            break
        if started:
            out.append(ln)
    return out


def _capture_bulleted_items(block_lines: Iterable[str]) -> list[str]:
    # Captures only explicitly listed items with '-' or '•' bullets.
    #
    # Important: we intentionally anchor near the start of the line (allowing ASCII-box
    # borders like '│') so we don't accidentally treat in-line hyphens as bullets.
    item_re = re.compile(r"^\s*(?:[│|]\s*)*([\-•])\s+(.+?)\s*(?:[│|]\s*)*$")
    items: list[str] = []
    for ln in block_lines:
        m = item_re.match(ln)
        if m:
            val = m.group(2).strip()
            # Normalize whitespace and trim any lingering ASCII art.
            val = val.strip("│|").strip()
            val = re.sub(r"\s+", " ", val)
            items.append(val)
    return items


def _extract_schemas(lines: list[str]) -> dict[str, list[dict[str, str]]]:
    create_table_re = re.compile(r"^CREATE TABLE\s+([a-zA-Z0-9_\.]+)\s*\($")
    col_re = re.compile(r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s+([^,]+?)(?:,\s*)?(?:--\s*(.*))?$")

    schemas: dict[str, list[dict[str, str]]] = {}
    in_table: str | None = None

    for ln in lines:
        m = create_table_re.match(ln)
        if m:
            in_table = m.group(1)
            schemas[in_table] = []
            continue

        if not in_table:
            continue

        if ln.strip().startswith(")"):
            in_table = None
            continue

        if not ln.strip() or ln.strip().startswith("--"):
            continue

        m2 = col_re.match(ln)
        if not m2:
            continue

        name = m2.group(1)
        typ = m2.group(2).strip()
        comment = (m2.group(3) or "").strip()

        if name.upper() in {"USING", "PARTITIONED", "LOCATION", "TBLPROPERTIES"}:
            continue

        schemas[in_table].append({"name": name, "type": typ, "comment": comment})

    return schemas


def _extract_detection_matrix_labels(block_lines: Iterable[str]) -> list[str]:
    # Lines look like: "   ├─ Cardiac Event (heart attack, arrhythmia)"
    # We capture the label before any parenthesis.
    # In the source, the primary detection labels use leading tree glyphs without
    # being nested behind an ASCII-box border. We intentionally only collect these
    # top-level labels to avoid pulling in explanatory sub-bullets (e.g.
    # "Characteristic broadband sound").
    mat_det_re = re.compile(r"^\s*[├└]─\s+([^\(]+?)(?:\s*\(|\s*$)")
    labels: list[str] = []
    for ln in block_lines:
        m = mat_det_re.match(ln)
        if not m:
            continue
        label = m.group(1).strip()
        if not label:
            continue
        # Drop obvious headings (e.g., "A. ...") and colon-terminated phrases.
        if re.match(r"^[A-D]\.\s*$", label):
            continue
        if label.endswith(":"):
            continue
        label = re.sub(r"\s+", " ", label)
        labels.append(label)
    return labels


def _md_escape_table_cell(s: str) -> str:
    return s.replace("\\", "\\\\").replace("|", "\\|")


def build_catalog(source_md: Path) -> tuple[list[Item], dict[str, list[dict[str, str]]]]:
    text = source_md.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    schemas = _extract_schemas(lines)

    per_frame_block = _extract_block(lines, r"Extracted Features per frame:", r"Total:")
    agg_f1_block = _extract_block(lines, r"F1: CALL-LEVEL AGGREGATED FEATURES", r"F2: RISK SCORE FEATURES")
    risk_f2_block = _extract_block(lines, r"F2: RISK SCORE FEATURES", r"Track B: Real-Time Call Accumulation")
    detection_matrix_block = _extract_block(lines, r"DETECTION MATRIX:", r"Summary Table: ML Required vs")

    per_frame_items = _capture_bulleted_items(per_frame_block)
    agg_f1_items = _capture_bulleted_items(agg_f1_block)
    risk_f2_items = _capture_bulleted_items(risk_f2_block)
    detection_matrix_items = _extract_detection_matrix_labels(detection_matrix_block)

    # Deduplicate by case-insensitive exact match of the full string.
    reg: dict[str, dict[str, object]] = {}

    def add_item(name: str, source: str, detail: str | None = None) -> None:
        key = name.strip()
        if not key:
            return
        norm = key.lower()
        rec = reg.get(norm)
        if not rec:
            reg[norm] = {"name": key, "sources": set([source]), "details": set([detail]) if detail else set()}
            return
        rec["sources"].add(source)  # type: ignore[union-attr]
        if detail:
            rec["details"].add(detail)  # type: ignore[union-attr]

    ident_re = re.compile(r"^[a-z_][a-z0-9_]*$", re.IGNORECASE)

    def add_narrative(raw: str, source: str) -> None:
        # Many narrative bullets are written like:
        #   "call_duration_seconds: Total length"
        # or:
        #   "violence_risk_score: 0-1"
        # When the left side looks like an identifier, we treat it as the feature name
        # and record the right side as a detail. Otherwise we keep the full text as-is.
        if ":" in raw:
            left, right = raw.split(":", 1)
            left = left.strip()
            right = right.strip()
            if ident_re.match(left) and right:
                add_item(left, source, right)
                return
        add_item(raw, source)

    for table, cols in schemas.items():
        for c in cols:
            add_item(c["name"], f"schema:{table}", c["comment"] if c["comment"] else None)

    for it in per_frame_items:
        add_narrative(it, "narrative:per-frame-list")
    for it in agg_f1_items:
        add_narrative(it, "narrative:F1-aggregates")
    for it in risk_f2_items:
        add_narrative(it, "narrative:F2-risk-features")
    for it in detection_matrix_items:
        add_item(it, "narrative:detection-matrix")

    items: list[Item] = []
    for rec in sorted(reg.values(), key=lambda r: str(r["name"]).lower()):
        name = str(rec["name"])
        sources = tuple(sorted(rec["sources"]))  # type: ignore[arg-type]
        details = tuple(sorted(rec["details"]))  # type: ignore[arg-type]
        items.append(Item(name=name, sources=sources, details=details))

    return items, schemas


def write_markdown(out_path: Path, items: list[Item], schemas: dict[str, list[dict[str, str]]]) -> None:
    out_lines: list[str] = []
    out_lines.append("# Feature Catalog (Deduplicated) — extracted from `some_more_features.md`")
    out_lines.append("")
    out_lines.append(
        "**Source of truth:** `some_more_features.md` (this file was generated by parsing that document only; no external additions)."
    )
    out_lines.append("")

    out_lines.append("## What this includes")
    out_lines.append("")
    out_lines.append("- **Schema fields**: all column names from each `CREATE TABLE ...` block in the document.")
    out_lines.append(
        "- **Narrative feature lists**: per-frame features, call-level aggregates (F1), risk features (F2), and detection labels from the detection matrix — only where the document explicitly lists them."
    )
    out_lines.append("- **Uniqueness**: items are deduplicated by case-insensitive exact string match.")
    out_lines.append("")

    out_lines.append("## Quick index (all unique items)")
    out_lines.append("")
    for it in items:
        out_lines.append(f"- [`{it.name}`](#{_slug(it.name)})")
    out_lines.append("")

    out_lines.append("## Unique item details")
    out_lines.append("")
    for it in items:
        out_lines.append(f"### `{it.name}`")
        out_lines.append("")
        out_lines.append("**Appears in:**")
        out_lines.append("")
        for s in it.sources:
            out_lines.append(f"- `{s}`")
        out_lines.append("")
        if it.details:
            out_lines.append("**Description (verbatim from schema comments where available):**")
            out_lines.append("")
            for d in it.details:
                out_lines.append(f"- {d}")
            out_lines.append("")
        else:
            out_lines.append("**Description:** Not explicitly described beyond its name in `some_more_features.md`.")
            out_lines.append("")

    out_lines.append("## Appendix: Table schemas (as parsed)")
    out_lines.append("")
    for table in sorted(schemas.keys()):
        out_lines.append(f"### `{table}`")
        out_lines.append("")
        out_lines.append("| column | type (as written) | comment (if any) |")
        out_lines.append("|---|---|---|")
        for c in schemas[table]:
            comment = _md_escape_table_cell(c["comment"]) if c["comment"] else ""
            out_lines.append(f"| `{c['name']}` | `{c['type']}` | {comment} |")
        out_lines.append("")

    out_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    src = repo_root / "docs" / "archive" / "some_more_features" / "some_more_features.md"
    out = repo_root / "docs" / "generated" / "features_catalog_from_some_more_features.md"

    items, schemas = build_catalog(src)
    write_markdown(out, items, schemas)
    print(f"Wrote {out} ({len(items)} unique items; {len(schemas)} tables parsed).")


if __name__ == "__main__":
    main()


