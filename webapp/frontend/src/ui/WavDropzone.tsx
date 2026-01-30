import { useCallback } from "react";

export function WavDropzone(props: { file: File | null; onFile: (f: File) => void }) {
  const onPick = useCallback(
    (f: File | null) => {
      if (!f) return;
      if (!f.name.toLowerCase().endsWith(".wav")) {
        alert("Please select a .wav file.");
        return;
      }
      props.onFile(f);
    },
    [props],
  );

  return (
    <div className="rounded-2xl border border-dashed border-slate-800 bg-slate-950/40 p-4">
      <div className="text-xs text-slate-400">WAV (16-bit PCM) — drag & drop or browse</div>
      <div className="mt-3 flex items-center gap-3">
        <input
          type="file"
          accept=".wav,audio/wav"
          onChange={(e) => onPick(e.target.files?.[0] ?? null)}
          className="block w-full text-sm text-slate-300 file:mr-3 file:rounded-lg file:border-0 file:bg-slate-800 file:px-3 file:py-2 file:text-sm file:font-semibold file:text-slate-100 hover:file:bg-slate-700"
        />
      </div>
      {props.file ? (
        <div className="mt-3 rounded-xl border border-slate-800 bg-slate-950 p-3">
          <div className="text-sm font-semibold truncate">{props.file.name}</div>
          <div className="mt-1 text-xs text-slate-400">{(props.file.size / (1024 * 1024)).toFixed(2)} MB</div>
        </div>
      ) : (
        <div className="mt-3 text-xs text-slate-500">
          Tip: try `data/samples/911_multi_scenario_180s/audio/911_multi_scenario_180s.wav`
        </div>
      )}
    </div>
  );
}


