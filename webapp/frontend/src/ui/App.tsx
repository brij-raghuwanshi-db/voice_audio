import { useMemo, useState } from "react";
import { analyzeWav, type AnalyzeResponse, type Finding, type Region } from "../lib/api";
import { FeatureSummary } from "./FeatureSummary";
import { FindingsPanel } from "./FindingsPanel";
import { HelpModal } from "./HelpModal";
import { SpeakerCharts } from "./SpeakerCharts";
import { TimelineCharts } from "./TimelineCharts";
import { WavDropzone } from "./WavDropzone";
import { Waveform } from "./Waveform";

function severityRank(s: Finding["severity"]): number {
  switch (s) {
    case "critical":
      return 0;
    case "warning":
      return 1;
    case "notice":
      return 2;
    case "info":
      return 3;
    default:
      return 9;
  }
}

export function App() {
  const [file, setFile] = useState<File | null>(null);
  const [analysis, setAnalysis] = useState<AnalyzeResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [helpOpen, setHelpOpen] = useState(false);

  const [includeTrajectories, setIncludeTrajectories] = useState(true);
  const [trajectoryHz, setTrajectoryHz] = useState(10);
  const [includeDiarization, setIncludeDiarization] = useState(true);
  const [diarizationMaxSpeakers, setDiarizationMaxSpeakers] = useState(4);
  const [persist, setPersist] = useState(true);

  const regions: Region[] = analysis?.events?.regions ?? [];

  const findingsSorted = useMemo(() => {
    const f = analysis?.findings ?? [];
    return [...f].sort((a, b) => severityRank(a.severity) - severityRank(b.severity));
  }, [analysis]);

  async function onAnalyze() {
    if (!file) return;
    setBusy(true);
    setErr(null);
    try {
      const res = await analyzeWav(file, {
        includeTrajectories,
        trajectoryHz,
        includeDiarization,
        diarizationMaxSpeakers,
        persist,
      });
      setAnalysis(res);
    } catch (e: any) {
      setErr(String(e?.message ?? e));
      setAnalysis(null);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen">
      <HelpModal open={helpOpen} onClose={() => setHelpOpen(false)} />
      <header className="border-b border-slate-800 bg-slate-950/60 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="space-y-1">
            <div className="text-lg font-semibold">voice_audio UI</div>
            <div className="text-sm text-slate-400">
              Upload a WAV → extract DSP features → explore timelines + rule-based interpretations.
            </div>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => setHelpOpen(true)}
              className="rounded-xl border border-slate-800 bg-slate-950 px-4 py-2 text-sm font-semibold text-slate-100 hover:bg-slate-900"
            >
              Guide
            </button>
            <div className="text-xs text-slate-400">
              Backend: <span className="font-mono">/api/analyze</span>
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto grid max-w-7xl grid-cols-1 gap-6 px-6 py-6 lg:grid-cols-12">
        <aside className="lg:col-span-4">
          {!analysis ? (
            <div className="mb-6 rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
              <div className="text-sm font-semibold">New here?</div>
              <div className="mt-2 text-sm text-slate-400">
                Open the in-app guide for architecture, usage, and “what does this mean?” explanations.
              </div>
              <button
                onClick={() => setHelpOpen(true)}
                className="mt-3 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-500"
              >
                Open Guide
              </button>
            </div>
          ) : null}
          <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
            <div className="text-sm font-semibold">1) Upload</div>
            <div className="mt-3">
              <WavDropzone
                file={file}
                onFile={(f) => {
                  setFile(f);
                  setAnalysis(null);
                  setErr(null);
                }}
              />
            </div>

            <div className="mt-5 text-sm font-semibold">2) Extraction options</div>
            <div className="mt-3 space-y-3 text-sm">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  className="accent-indigo-500"
                  checked={includeTrajectories}
                  onChange={(e) => setIncludeTrajectories(e.target.checked)}
                />
                Include trajectories (for charts)
              </label>

              <div className="flex items-center gap-3">
                <div className="w-40 text-slate-400">Trajectory Hz</div>
                <input
                  type="number"
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-indigo-600"
                  min={1}
                  max={200}
                  step={1}
                  value={trajectoryHz}
                  onChange={(e) => setTrajectoryHz(Math.max(1, Math.min(200, Number(e.target.value) || 10)))}
                  disabled={!includeTrajectories}
                />
              </div>

              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  className="accent-indigo-500"
                  checked={includeDiarization}
                  onChange={(e) => setIncludeDiarization(e.target.checked)}
                />
                Include baseline diarization (MFCC + k-means)
              </label>

              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  className="accent-indigo-500"
                  checked={persist}
                  onChange={(e) => setPersist(e.target.checked)}
                />
                Store analysis on backend (saves JSON locally)
              </label>

              <div className="flex items-center gap-3">
                <div className="w-40 text-slate-400">Max speakers</div>
                <input
                  type="number"
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm outline-none focus:border-indigo-600"
                  min={1}
                  max={10}
                  step={1}
                  value={diarizationMaxSpeakers}
                  onChange={(e) => setDiarizationMaxSpeakers(Math.max(1, Math.min(10, Number(e.target.value) || 4)))}
                  disabled={!includeDiarization}
                />
              </div>

              <button
                onClick={onAnalyze}
                disabled={!file || busy}
                className="mt-2 w-full rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-500 disabled:cursor-not-allowed disabled:bg-slate-800"
              >
                {busy ? "Analyzing…" : "Analyze WAV"}
              </button>

              {analysis?.meta?.persisted && analysis?.meta?.analysis_id ? (
                <div className="rounded-xl border border-slate-800 bg-slate-950 p-3 text-xs text-slate-300">
                  <div className="font-semibold">Saved</div>
                  <div className="mt-1 font-mono break-all">{analysis.meta.analysis_id}</div>
                </div>
              ) : null}

              {err ? (
                <div className="rounded-xl border border-rose-900/60 bg-rose-950/40 p-3 text-sm text-rose-200">
                  <div className="font-semibold">Error</div>
                  <div className="mt-1 font-mono text-xs">{err}</div>
                </div>
              ) : null}
            </div>
          </div>

          {analysis ? (
            <div className="mt-6">
              <FeatureSummary features={analysis.features} />
            </div>
          ) : null}
        </aside>

        <section className="lg:col-span-8 space-y-6">
          <div className="rounded-2xl border border-slate-800 bg-slate-950/40 p-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm font-semibold">Timeline</div>
                <div className="mt-1 text-xs text-slate-400">
                  Waveform + diarization/dropout regions. (Audio is uploaded to your local backend for feature extraction; it isn’t stored.)
                </div>
              </div>
            </div>
            <div className="mt-4">
              <Waveform file={file} regions={regions} />
            </div>
          </div>

          <TimelineCharts analysis={analysis} regions={regions} />

          <SpeakerCharts analysis={analysis} />

          <FindingsPanel findings={findingsSorted} reportMarkdown={analysis?.report_markdown ?? ""} />
        </section>
      </main>
    </div>
  );
}


