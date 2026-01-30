import { useMemo, useState } from "react";
import type { AnalyzeResponse, Region } from "../lib/api";
import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceArea,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

type Point = { t: number; energy: number | null; pitch: number | null };

function getFlat(features: any): any {
  if (features && typeof features === "object" && features._flat && typeof features._flat === "object") return features._flat;
  return features;
}

function toNumberOrNull(x: any): number | null {
  if (typeof x === "number" && Number.isFinite(x)) return x;
  return null;
}

export function TimelineCharts(props: { analysis: AnalyzeResponse | null; regions: Region[] }) {
  const [showPitch, setShowPitch] = useState(true);
  const [showEnergy, setShowEnergy] = useState(true);

  const data: Point[] = useMemo(() => {
    if (!props.analysis) return [];
    const flat = getFlat(props.analysis.features);
    const hz = props.analysis.timeline.trajectory_hz ?? 10;

    const pitch = Array.isArray(flat?.pitch_contour_trajectory) ? (flat.pitch_contour_trajectory as any[]) : null;
    const energy = Array.isArray(flat?.energy_contour_trajectory) ? (flat.energy_contour_trajectory as any[]) : null;
    const n = Math.max(pitch?.length ?? 0, energy?.length ?? 0);
    if (!n) return [];

    const out: Point[] = [];
    for (let i = 0; i < n; i++) {
      out.push({
        t: i / hz,
        pitch: pitch ? toNumberOrNull(pitch[i]) : null,
        energy: energy ? toNumberOrNull(energy[i]) : null,
      });
    }
    return out;
  }, [props.analysis]);

  const speakerRegions = useMemo(() => props.regions.filter((r) => r.kind === "speaker"), [props.regions]);
  const dropoutRegions = useMemo(() => props.regions.filter((r) => r.kind === "dropout"), [props.regions]);
  const sirenRegions = useMemo(() => props.regions.filter((r) => r.kind === "evidence_siren"), [props.regions]);
  const stressRegions = useMemo(() => props.regions.filter((r) => r.kind === "evidence_stress"), [props.regions]);

  if (!props.analysis) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
        <div className="text-sm font-semibold">Charts</div>
        <div className="mt-2 text-sm text-slate-400">Analyze a WAV to see pitch/energy trajectories.</div>
      </div>
    );
  }

  const flat = getFlat(props.analysis.features);
  const hasPitch = Array.isArray(flat?.pitch_contour_trajectory);
  const hasEnergy = Array.isArray(flat?.energy_contour_trajectory);
  const evidence = props.analysis.evidence ?? {};

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-sm font-semibold">Trajectories</div>
          <div className="mt-1 text-xs text-slate-400">Line charts aligned to the call timeline.</div>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              className="accent-indigo-500"
              checked={showEnergy}
              onChange={(e) => setShowEnergy(e.target.checked)}
              disabled={!hasEnergy}
            />
            Energy
          </label>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              className="accent-indigo-500"
              checked={showPitch}
              onChange={(e) => setShowPitch(e.target.checked)}
              disabled={!hasPitch}
            />
            Pitch
          </label>
        </div>
      </div>

      {!data.length ? (
        <div className="mt-4 text-sm text-slate-400">
          No trajectories returned. Enable “Include trajectories (for charts)” and re-run analysis.
        </div>
      ) : (
        <div className="mt-4 grid grid-cols-1 gap-4">
          {showEnergy ? (
            <div className="h-64 rounded-xl border border-slate-800 bg-slate-950 p-3">
              <div className="mb-2 text-xs font-semibold text-slate-300">Energy (RMS proxy)</div>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data}>
                  <CartesianGrid stroke="#1f2937" strokeDasharray="3 3" />
                  <XAxis dataKey="t" tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                  <YAxis tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                  <Tooltip
                    contentStyle={{ background: "#0b1220", border: "1px solid #1f2937", color: "#e2e8f0" }}
                    labelFormatter={(v) => `t=${Number(v).toFixed(2)}s`}
                  />
                  {speakerRegions.map((r) => (
                    <ReferenceArea
                      key={r.id}
                      x1={r.start_sec}
                      x2={r.end_sec}
                      fill="rgba(34, 197, 94, 0.08)"
                      strokeOpacity={0}
                    />
                  ))}
                  {dropoutRegions.map((r) => (
                    <ReferenceArea
                      key={r.id}
                      x1={r.start_sec}
                      x2={r.end_sec}
                      fill="rgba(244, 63, 94, 0.12)"
                      strokeOpacity={0}
                    />
                  ))}
                  {sirenRegions.map((r) => (
                    <ReferenceArea
                      key={r.id}
                      x1={r.start_sec}
                      x2={r.end_sec}
                      fill="rgba(245, 158, 11, 0.10)"
                      strokeOpacity={0}
                    />
                  ))}
                  {stressRegions.map((r) => (
                    <ReferenceArea
                      key={r.id}
                      x1={r.start_sec}
                      x2={r.end_sec}
                      fill="rgba(168, 85, 247, 0.10)"
                      strokeOpacity={0}
                    />
                  ))}
                  <Line type="monotone" dataKey="energy" stroke="#60a5fa" dot={false} strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : null}

          {showPitch ? (
            <div className="h-64 rounded-xl border border-slate-800 bg-slate-950 p-3">
              <div className="mb-2 text-xs font-semibold text-slate-300">Pitch (Hz; heuristic tracker)</div>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data}>
                  <CartesianGrid stroke="#1f2937" strokeDasharray="3 3" />
                  <XAxis dataKey="t" tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                  <YAxis tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                  <Tooltip
                    contentStyle={{ background: "#0b1220", border: "1px solid #1f2937", color: "#e2e8f0" }}
                    labelFormatter={(v) => `t=${Number(v).toFixed(2)}s`}
                  />
                  {speakerRegions.map((r) => (
                    <ReferenceArea
                      key={r.id}
                      x1={r.start_sec}
                      x2={r.end_sec}
                      fill="rgba(34, 197, 94, 0.08)"
                      strokeOpacity={0}
                    />
                  ))}
                  {dropoutRegions.map((r) => (
                    <ReferenceArea
                      key={r.id}
                      x1={r.start_sec}
                      x2={r.end_sec}
                      fill="rgba(244, 63, 94, 0.12)"
                      strokeOpacity={0}
                    />
                  ))}
                  {sirenRegions.map((r) => (
                    <ReferenceArea
                      key={r.id}
                      x1={r.start_sec}
                      x2={r.end_sec}
                      fill="rgba(245, 158, 11, 0.10)"
                      strokeOpacity={0}
                    />
                  ))}
                  {stressRegions.map((r) => (
                    <ReferenceArea
                      key={r.id}
                      x1={r.start_sec}
                      x2={r.end_sec}
                      fill="rgba(168, 85, 247, 0.10)"
                      strokeOpacity={0}
                    />
                  ))}
                  <Line type="monotone" dataKey="pitch" stroke="#a78bfa" dot={false} strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : null}

          {Array.isArray(evidence.siren_band_ratio_600_1600) ? (
            <div className="h-56 rounded-xl border border-slate-800 bg-slate-950 p-3">
              <div className="mb-2 text-xs font-semibold text-slate-300">Siren evidence (proxy): band ratio 600–1600 Hz</div>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={evidence.siren_band_ratio_600_1600.map((v, i) => ({
                    t: i / (evidence.trajectory_hz ?? 10),
                    v,
                  }))}
                >
                  <CartesianGrid stroke="#1f2937" strokeDasharray="3 3" />
                  <XAxis dataKey="t" tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                  <YAxis tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" domain={[0, "auto"]} />
                  <Tooltip
                    contentStyle={{ background: "#0b1220", border: "1px solid #1f2937", color: "#e2e8f0" }}
                    labelFormatter={(v) => `t=${Number(v).toFixed(2)}s`}
                  />
                  {typeof evidence.siren_threshold === "number" ? (
                    <ReferenceLine y={evidence.siren_threshold} stroke="#f59e0b" strokeDasharray="6 4" />
                  ) : null}
                  <Line type="monotone" dataKey="v" stroke="#f59e0b" dot={false} strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : null}

          {Array.isArray(evidence.stress_proxy) ? (
            <div className="h-56 rounded-xl border border-slate-800 bg-slate-950 p-3">
              <div className="mb-2 text-xs font-semibold text-slate-300">Stress evidence (proxy): energy + pitch instability</div>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={evidence.stress_proxy.map((v, i) => ({
                    t: i / (evidence.trajectory_hz ?? 10),
                    v,
                  }))}
                >
                  <CartesianGrid stroke="#1f2937" strokeDasharray="3 3" />
                  <XAxis dataKey="t" tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                  <YAxis tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" domain={[0, 1]} />
                  <Tooltip
                    contentStyle={{ background: "#0b1220", border: "1px solid #1f2937", color: "#e2e8f0" }}
                    labelFormatter={(v) => `t=${Number(v).toFixed(2)}s`}
                  />
                  {typeof evidence.stress_threshold === "number" ? (
                    <ReferenceLine y={evidence.stress_threshold} stroke="#a855f7" strokeDasharray="6 4" />
                  ) : null}
                  <Line type="monotone" dataKey="v" stroke="#a855f7" dot={false} strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : null}
        </div>
      )}
    </div>
  );
}


