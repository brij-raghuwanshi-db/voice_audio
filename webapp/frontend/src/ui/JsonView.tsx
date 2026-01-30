import { useMemo, useState } from "react";

type Json = null | boolean | number | string | Json[] | { [k: string]: Json };

function isPlainObject(v: any): v is Record<string, any> {
  return v != null && typeof v === "object" && !Array.isArray(v);
}

function typeLabel(v: any): string {
  if (v === null) return "null";
  if (Array.isArray(v)) return `array(${v.length})`;
  return typeof v;
}

function fmtScalar(v: any): { text: string; cls: string } {
  if (v === null) return { text: "null", cls: "text-slate-400" };
  if (typeof v === "string") return { text: JSON.stringify(v), cls: "text-emerald-300" };
  if (typeof v === "number") return { text: Number.isFinite(v) ? String(v) : "null", cls: "text-sky-300" };
  if (typeof v === "boolean") return { text: v ? "true" : "false", cls: "text-amber-300" };
  return { text: String(v), cls: "text-slate-200" };
}

function KeyBadge(props: { text: string }) {
  return <span className="rounded-md border border-slate-800 bg-slate-950 px-2 py-0.5 text-xs text-slate-300">{props.text}</span>;
}

function JsonNode(props: { k?: string; v: any; depth: number; collapseFromDepth: number }) {
  const { k, v, depth, collapseFromDepth } = props;
  const isObj = isPlainObject(v);
  const isArr = Array.isArray(v);
  const isContainer = isObj || isArr;
  const [open, setOpen] = useState(depth < collapseFromDepth);

  const indent = { paddingLeft: `${depth * 14}px` };

  if (!isContainer) {
    const s = fmtScalar(v);
    return (
      <div className="font-mono text-xs leading-6" style={indent}>
        {k != null ? (
          <>
            <span className="text-slate-400">{k}</span>
            <span className="text-slate-500">: </span>
          </>
        ) : null}
        <span className={s.cls}>{s.text}</span>
      </div>
    );
  }

  const entries: Array<[string, any]> = useMemo(() => {
    if (isArr) return (v as any[]).map((x, i) => [String(i), x]);
    const obj = v as Record<string, any>;
    return Object.keys(obj)
      .sort()
      .map((kk) => [kk, obj[kk]]);
  }, [isArr, v]);

  return (
    <div className="font-mono text-xs leading-6">
      <div className="flex items-center gap-2" style={indent}>
        <button
          className="rounded-md border border-slate-800 bg-slate-950 px-2 py-0.5 text-xs text-slate-200 hover:bg-slate-900"
          onClick={() => setOpen((x) => !x)}
        >
          {open ? "−" : "+"}
        </button>
        {k != null ? <span className="text-slate-300">{k}</span> : <span className="text-slate-300">(root)</span>}
        <KeyBadge text={typeLabel(v)} />
      </div>

      {open ? (
        <div className="mt-1">
          {entries.length ? (
            entries.map(([kk, vv]) => <JsonNode key={`${k ?? "root"}.${kk}`} k={kk} v={vv} depth={depth + 1} collapseFromDepth={collapseFromDepth} />)
          ) : (
            <div className="text-slate-500" style={{ paddingLeft: `${(depth + 1) * 14}px` }}>
              (empty)
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
}

export function JsonView(props: { value: any; collapseFromDepth?: number }) {
  const collapseFromDepth = props.collapseFromDepth ?? 3;
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
      <JsonNode v={props.value as Json} depth={0} collapseFromDepth={collapseFromDepth} />
    </div>
  );
}


