import { useMemo, useState } from "react";
import type { AnalyzeResponse } from "../lib/api";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Point = { t: number; v: number | null };

function getFlat(features: any): any {
  if (features && typeof features === "object" && features._flat && typeof features._flat === "object") return features._flat;
  return features;
}

function toNumberOrNull(x: any): number | null {
  if (typeof x === "number" && Number.isFinite(x)) return x;
  return null;
}

function toLabel(speakerId: any, idx: number): string {
  if (typeof speakerId === "string" && speakerId.trim()) return speakerId;
  return `SPEAKER_${idx}`;
}

export function SpeakerCharts(props: { analysis: AnalyzeResponse | null }) {
  const [showEnergy, setShowEnergy] = useState(true);
  const [showPitch, setShowPitch] = useState(false);

  const { speakers, hz, hasTrajectory } = useMemo(() => {
    if (!props.analysis) return { speakers: [] as any[], hz: 10, hasTrajectory: false };
    const flat = getFlat(props.analysis.features);

    const hz = props.analysis.timeline.trajectory_hz ?? 10;
    const spkTraj = Array.isArray(flat?.diarization_speaker_trajectory) ? (flat.diarization_speaker_trajectory as any[]) : null;
    const pitch = Array.isArray(flat?.pitch_contour_trajectory) ? (flat.pitch_contour_trajectory as any[]) : null;
    const energy = Array.isArray(flat?.energy_contour_trajectory) ? (flat.energy_contour_trajectory as any[]) : null;

    const ids = Array.isArray(flat?.diarization_speaker_ids) ? (flat.diarization_speaker_ids as any[]) : [];
    const ratios = Array.isArray(flat?.diarization_speaker_time_ratio) ? (flat.diarization_speaker_time_ratio as any[]) : [];
    const durs = Array.isArray(flat?.diarization_speaker_durations_sec) ? (flat.diarization_speaker_durations_sec as any[]) : [];

    const n = Math.max(spkTraj?.length ?? 0, pitch?.length ?? 0, energy?.length ?? 0);
    if (!n || !spkTraj) return { speakers: [], hz, hasTrajectory: false };

    // Determine unique speakers from the trajectory (baseline uses int indices; None for non-speech)
    const seen = new Set<number>();
    for (let i = 0; i < spkTraj.length; i++) {
      const lab = spkTraj[i];
      if (typeof lab === "number" && Number.isFinite(lab) && lab >= 0) seen.add(Math.trunc(lab));
      if (typeof lab === "string" && lab.trim()) {
        // baseline might serialize ints as strings
        const parsed = Number(lab);
        if (Number.isFinite(parsed) && parsed >= 0) seen.add(Math.trunc(parsed));
      }
    }
    const speakerIdxs = Array.from(seen).sort((a, b) => a - b);

    const speakers = speakerIdxs.map((spkIdx) => {
      const label = toLabel(ids[spkIdx], spkIdx);
      const ratio = typeof ratios[spkIdx] === "number" ? ratios[spkIdx] : null;
      const dur = typeof durs[spkIdx] === "number" ? durs[spkIdx] : null;

      const energySeries: Point[] = [];
      const pitchSeries: Point[] = [];

      for (let i = 0; i < n; i++) {
        const lab = spkTraj[i];
        const labNum =
          typeof lab === "number"
            ? Math.trunc(lab)
            : typeof lab === "string" && lab.trim() && Number.isFinite(Number(lab))
              ? Math.trunc(Number(lab))
              : null;

        const active = labNum === spkIdx;
        const t = i / hz;

        energySeries.push({ t, v: active && energy ? toNumberOrNull(energy[i]) : null });
        pitchSeries.push({ t, v: active && pitch ? toNumberOrNull(pitch[i]) : null });
      }

      return { spkIdx, label, ratio, dur, energySeries, pitchSeries };
    });

    return { speakers, hz, hasTrajectory: true };
  }, [props.analysis]);

  if (!props.analysis) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
        <div className="text-sm font-semibold">Per-speaker breakdown</div>
        <div className="mt-2 text-sm text-slate-400">Analyze a WAV (with diarization + trajectories) to see per-speaker charts.</div>
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-sm font-semibold">Per-speaker breakdown</div>
          <div className="mt-1 text-xs text-slate-400">
            Uses <span className="font-mono">diarization_speaker_trajectory</span> aligned to trajectories (≈{hz} Hz). Gaps mean “not
            that speaker”.
          </div>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              className="accent-indigo-500"
              checked={showEnergy}
              onChange={(e) => setShowEnergy(e.target.checked)}
            />
            Energy
          </label>
          <label className="flex items-center gap-2">
            <input type="checkbox" className="accent-indigo-500" checked={showPitch} onChange={(e) => setShowPitch(e.target.checked)} />
            Pitch
          </label>
        </div>
      </div>

      {!hasTrajectory ? (
        <div className="mt-4 text-sm text-slate-400">
          No diarization trajectory found. Enable “Include baseline diarization” and “Include trajectories” and re-run analysis.
        </div>
      ) : !speakers.length ? (
        <div className="mt-4 text-sm text-slate-400">No speakers detected in the diarization trajectory.</div>
      ) : (
        <div className="mt-4 space-y-4">
          {speakers.map((s: any) => (
            <div key={s.spkIdx} className="rounded-xl border border-slate-800 bg-slate-950 p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="text-sm font-semibold">{s.label}</div>
                <div className="text-xs text-slate-400">
                  {s.ratio != null ? `time_ratio=${s.ratio.toFixed(3)}` : "time_ratio=—"}
                  {s.dur != null ? ` · duration=${s.dur.toFixed(1)}s` : ""}
                </div>
              </div>

              <div className="mt-3 grid grid-cols-1 gap-3">
                {showEnergy ? (
                  <div className="h-48 rounded-xl border border-slate-800 bg-slate-950 p-3">
                    <div className="mb-2 text-xs font-semibold text-slate-300">Energy</div>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={s.energySeries}>
                        <CartesianGrid stroke="#1f2937" strokeDasharray="3 3" />
                        <XAxis dataKey="t" tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                        <YAxis tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                        <Tooltip
                          contentStyle={{ background: "#0b1220", border: "1px solid #1f2937", color: "#e2e8f0" }}
                          labelFormatter={(v) => `t=${Number(v).toFixed(2)}s`}
                        />
                        <Line type="monotone" dataKey="v" stroke="#60a5fa" dot={false} strokeWidth={2} connectNulls={false} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                ) : null}

                {showPitch ? (
                  <div className="h-48 rounded-xl border border-slate-800 bg-slate-950 p-3">
                    <div className="mb-2 text-xs font-semibold text-slate-300">Pitch (Hz)</div>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={s.pitchSeries}>
                        <CartesianGrid stroke="#1f2937" strokeDasharray="3 3" />
                        <XAxis dataKey="t" tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                        <YAxis tick={{ fill: "#94a3b8", fontSize: 12 }} stroke="#334155" />
                        <Tooltip
                          contentStyle={{ background: "#0b1220", border: "1px solid #1f2937", color: "#e2e8f0" }}
                          labelFormatter={(v) => `t=${Number(v).toFixed(2)}s`}
                        />
                        <Line type="monotone" dataKey="v" stroke="#a78bfa" dot={false} strokeWidth={2} connectNulls={false} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                ) : null}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}


