import { useEffect, useMemo, useRef, useState } from "react";
import WaveSurfer from "wavesurfer.js";
import RegionsPlugin from "wavesurfer.js/dist/plugins/regions.esm.js";
import type { Region } from "../lib/api";

function colorForRegion(r: Region): string {
  if (r.kind === "dropout") return "rgba(244, 63, 94, 0.25)"; // rose
  if (r.kind === "speaker") return "rgba(34, 197, 94, 0.18)"; // green
  if (r.kind === "evidence_siren") return "rgba(245, 158, 11, 0.22)"; // amber
  if (r.kind === "evidence_stress") return "rgba(168, 85, 247, 0.18)"; // purple
  return "rgba(59, 130, 246, 0.18)"; // blue
}

export function Waveform(props: { file: File | null; regions: Region[] }) {
  const hostRef = useRef<HTMLDivElement | null>(null);
  const waveRef = useRef<WaveSurfer | null>(null);
  const [ready, setReady] = useState(false);

  const audioUrl = useMemo(() => {
    if (!props.file) return null;
    return URL.createObjectURL(props.file);
  }, [props.file]);

  useEffect(() => {
    return () => {
      if (audioUrl) URL.revokeObjectURL(audioUrl);
    };
  }, [audioUrl]);

  useEffect(() => {
    if (!hostRef.current) return;
    waveRef.current?.destroy();
    setReady(false);

    if (!audioUrl) return;

    const ws = WaveSurfer.create({
      container: hostRef.current,
      height: 120,
      waveColor: "#334155",
      progressColor: "#6366f1",
      cursorColor: "#94a3b8",
      barWidth: 2,
      barGap: 1,
      normalize: true,
      plugins: [RegionsPlugin.create()],
    });

    waveRef.current = ws;
    ws.load(audioUrl);
    ws.on("ready", () => setReady(true));

    return () => {
      ws.destroy();
    };
  }, [audioUrl]);

  useEffect(() => {
    const ws = waveRef.current;
    if (!ws || !ready) return;

    // wavesurfer v7 types are conservative; plugin access is easiest via `any`.
    const plugins = (ws as any).getActivePlugins?.() ?? {};
    const regionsPlugin = plugins?.regions ?? plugins?.find?.((p: any) => p?.name === "regions");
    if (regionsPlugin?.clearRegions) regionsPlugin.clearRegions();

    for (const r of props.regions) {
      if (!(r.end_sec > r.start_sec)) continue;
      regionsPlugin?.addRegion?.({
        id: r.id,
        start: r.start_sec,
        end: r.end_sec,
        color: colorForRegion(r),
        content: r.label,
        drag: false,
        resize: false,
      });
    }
  }, [props.regions, ready]);

  return (
    <div className="space-y-3">
      <div ref={hostRef} className="rounded-xl border border-slate-800 bg-slate-950" />
      <div className="flex flex-wrap items-center gap-2 text-xs text-slate-400">
        <button
          className="rounded-lg border border-slate-800 bg-slate-950 px-3 py-1 hover:bg-slate-900 disabled:opacity-50"
          disabled={!ready}
          onClick={() => waveRef.current?.playPause()}
        >
          Play/Pause
        </button>
        <button
          className="rounded-lg border border-slate-800 bg-slate-950 px-3 py-1 hover:bg-slate-900 disabled:opacity-50"
          disabled={!ready}
          onClick={() => {
            const ws = waveRef.current;
            if (!ws) return;
            ws.pause();
            ws.setTime(0);
          }}
        >
          Stop
        </button>
        <div className="ml-auto flex items-center gap-2">
          <span className="inline-block h-2 w-2 rounded-full bg-rose-400" />
          Dropout
          <span className="ml-3 inline-block h-2 w-2 rounded-full bg-green-400" />
          Speaker segment
          <span className="ml-3 inline-block h-2 w-2 rounded-full bg-amber-400" />
          Siren evidence (proxy)
          <span className="ml-3 inline-block h-2 w-2 rounded-full bg-purple-400" />
          Stress evidence (proxy)
        </div>
      </div>
    </div>
  );
}


