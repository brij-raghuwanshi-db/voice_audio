import { JsonView } from "./JsonView";

function get(obj: any, path: string[]): any {
  let cur = obj;
  for (const p of path) {
    if (!cur || typeof cur !== "object") return undefined;
    cur = cur[p];
  }
  return cur;
}

function fmt(x: any, digits = 3): string {
  if (typeof x === "number" && Number.isFinite(x)) return x.toFixed(digits);
  if (typeof x === "string") return x;
  if (typeof x === "boolean") return x ? "true" : "false";
  return "—";
}

function Card(props: { title: string; value: string; hint?: string }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
      <div className="text-xs text-slate-400">{props.title}</div>
      <div className="mt-1 text-base font-semibold">{props.value}</div>
      {props.hint ? <div className="mt-1 text-xs text-slate-500">{props.hint}</div> : null}
    </div>
  );
}

export function FeatureSummary(props: { features: any }) {
  const f = props.features;

  const duration = get(f, ["meta", "duration_sec"]) ?? get(f, ["meta", "duration_seconds"]);
  const sr = get(f, ["meta", "sample_rate"]);
  const bg = get(f, ["background", "background_sound_id"]);
  const siren = get(f, ["background", "siren_detected"]);
  const echo = get(f, ["environment", "echo_detected"]);
  const varatio = get(f, ["segmentation", "voice_activity_ratio"]);
  const pauses = get(f, ["segmentation", "pause_count"]);
  const snr = get(f, ["quality", "snr_db_est"]) ?? get(f, ["quality", "average_audio_snr_db"]);

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
      <div className="text-sm font-semibold">Key features</div>
      <div className="mt-3 grid grid-cols-2 gap-3">
        <Card title="Duration" value={duration ? `${fmt(duration, 2)}s` : "—"} />
        <Card title="Sample rate" value={sr ? `${fmt(sr, 0)} Hz` : "—"} />
        <Card title="Voice activity ratio" value={fmt(varatio, 3)} hint="Non-silence fraction (heuristic)" />
        <Card title="Pause count" value={fmt(pauses, 0)} hint="Contiguous silence segments" />
        <Card title="SNR (est)" value={snr != null ? `${fmt(snr, 1)} dB` : "—"} />
        <Card title="Background" value={bg ? String(bg) : "—"} hint={siren ? "Siren detected" : echo ? "Echo detected" : undefined} />
      </div>

      <details className="mt-4 rounded-xl border border-slate-800 bg-slate-950 p-3">
        <summary className="cursor-pointer text-xs font-semibold text-slate-300">Raw extracted JSON (nested v2)</summary>
        <div className="mt-3 max-h-96 overflow-auto">
          <JsonView value={f} collapseFromDepth={2} />
        </div>
      </details>
    </div>
  );
}


