export type Finding = {
  key: string | null;
  severity: "info" | "notice" | "warning" | "critical" | string | null;
  title: string | null;
  evidence: unknown;
  interpretation: string | null;
};

export type Timeline = {
  duration_sec: number | null;
  trajectory_hz: number | null;
  trajectory_points: number | null;
};

export type Region = {
  id: string;
  kind: "dropout" | "speaker" | string;
  label: string;
  start_sec: number;
  end_sec: number;
  severity: "info" | "notice" | "warning" | "critical" | string;
  meta?: Record<string, unknown>;
};

export type AnalyzeResponse = {
  features: any;
  findings: Finding[];
  report_markdown: string;
  timeline: Timeline;
  events: { regions: Region[] };
  evidence?: {
    trajectory_hz?: number;
    siren_band_ratio_600_1600?: number[];
    siren_threshold?: number;
    stress_proxy?: number[];
    stress_threshold?: number;
  };
  meta?: {
    original_filename?: string | null;
    created_at_epoch_sec?: number;
    analyze_duration_ms?: number;
    analysis_id?: string;
    persisted?: boolean;
  };
};

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

export async function analyzeWav(
  file: File,
  opts: {
    includeTrajectories: boolean;
    trajectoryHz: number;
    includeDiarization: boolean;
    diarizationMaxSpeakers: number;
    persist: boolean;
  },
): Promise<AnalyzeResponse> {
  const url = new URL("/api/analyze", API_BASE);
  url.searchParams.set("include_trajectories", String(opts.includeTrajectories));
  url.searchParams.set("trajectory_hz", String(opts.trajectoryHz));
  url.searchParams.set("include_diarization", String(opts.includeDiarization));
  url.searchParams.set("diarization_max_speakers", String(opts.diarizationMaxSpeakers));
  url.searchParams.set("persist", String(opts.persist));

  const fd = new FormData();
  fd.append("file", file);

  const res = await fetch(url.toString(), {
    method: "POST",
    body: fd,
  });
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const msg = body?.detail ?? `Request failed (${res.status})`;
    throw new Error(msg);
  }
  return body as AnalyzeResponse;
}


