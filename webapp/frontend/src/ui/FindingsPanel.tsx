import { useMemo, useState } from "react";
import type { Finding } from "../lib/api";
import { Markdown } from "./Markdown";
import { JsonView } from "./JsonView";

function badge(sev: Finding["severity"]) {
  switch (sev) {
    case "critical":
      return "bg-rose-600/20 text-rose-200 border-rose-800";
    case "warning":
      return "bg-amber-600/20 text-amber-200 border-amber-800";
    case "notice":
      return "bg-sky-600/20 text-sky-200 border-sky-800";
    case "info":
      return "bg-slate-700/20 text-slate-200 border-slate-800";
    default:
      return "bg-slate-700/20 text-slate-200 border-slate-800";
  }
}

function evidencePreview(v: unknown): string {
  if (v == null) return "";
  try {
    const s = JSON.stringify(v);
    if (s.length <= 220) return s;
    return s.slice(0, 220) + "…";
  } catch {
    return String(v);
  }
}

export function FindingsPanel(props: { findings: Finding[]; reportMarkdown: string }) {
  const [q, setQ] = useState("");
  const [sev, setSev] = useState<"all" | "critical" | "warning" | "notice" | "info">("all");
  const [showRawMarkdown, setShowRawMarkdown] = useState(false);

  const filtered = useMemo(() => {
    const qq = q.trim().toLowerCase();
    return props.findings.filter((f) => {
      if (sev !== "all" && f.severity !== sev) return false;
      if (!qq) return true;
      const hay = `${f.key ?? ""} ${f.title ?? ""} ${f.interpretation ?? ""} ${evidencePreview(f.evidence)}`.toLowerCase();
      return hay.includes(qq);
    });
  }, [props.findings, q, sev]);

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-sm font-semibold">Interpretations (rule-based)</div>
          <div className="mt-1 text-xs text-slate-400">
            These are derived from extracted DSP features only (no transcript/ASR).
          </div>
        </div>
        <div className="flex items-center gap-2">
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search findings…"
            className="w-56 rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-indigo-600"
          />
          <select
            className="rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-indigo-600"
            value={sev}
            onChange={(e) => setSev(e.target.value as any)}
          >
            <option value="all">All severities</option>
            <option value="critical">Critical</option>
            <option value="warning">Warning</option>
            <option value="notice">Notice</option>
            <option value="info">Info</option>
          </select>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-3">
        {filtered.map((f, idx) => (
          <div
            key={`${f.key ?? f.title ?? "finding"}_${idx}`}
            className="rounded-xl border border-slate-800 bg-slate-950 p-4"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="space-y-1">
                <div className="text-sm font-semibold">{f.title ?? "(untitled finding)"}</div>
                <div className="text-xs text-slate-500 font-mono">{f.key}</div>
              </div>
              <div className={`rounded-full border px-3 py-1 text-xs font-semibold ${badge(f.severity)}`}>
                {String(f.severity)}
              </div>
            </div>

            {f.interpretation ? <div className="mt-3 text-sm text-slate-200">{f.interpretation}</div> : null}

            {f.evidence ? (
              <details className="mt-3 rounded-lg border border-slate-800 bg-slate-950/60 p-3">
                <summary className="cursor-pointer text-xs font-semibold text-slate-300">Evidence</summary>
                <div className="mt-3 max-h-72 overflow-auto">
                  <JsonView value={f.evidence} collapseFromDepth={2} />
                </div>
              </details>
            ) : null}
          </div>
        ))}
        {!filtered.length ? <div className="text-sm text-slate-400">No findings match your filters.</div> : null}
      </div>

      <details className="mt-5 rounded-xl border border-slate-800 bg-slate-950 p-3">
        <summary className="cursor-pointer text-xs font-semibold text-slate-300">Markdown report</summary>
        <div className="mt-3 flex items-center justify-between gap-3">
          <div className="text-xs text-slate-500">
            Rendered view (recommended). Use raw mode if you want to copy/paste the Markdown.
          </div>
          <label className="flex items-center gap-2 text-xs text-slate-300">
            <input
              type="checkbox"
              className="accent-indigo-500"
              checked={showRawMarkdown}
              onChange={(e) => setShowRawMarkdown(e.target.checked)}
            />
            Raw
          </label>
        </div>
        {showRawMarkdown ? (
          <pre className="mt-3 max-h-80 overflow-auto rounded-lg border border-slate-800 bg-slate-950/80 p-3 text-xs text-slate-200">
            {props.reportMarkdown}
          </pre>
        ) : (
          <div className="mt-3 rounded-xl border border-slate-800 bg-slate-950/60 p-4">
            <Markdown markdown={props.reportMarkdown} />
          </div>
        )}
      </details>
    </div>
  );
}


