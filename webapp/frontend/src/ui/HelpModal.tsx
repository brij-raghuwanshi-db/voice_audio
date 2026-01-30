import { useMemo, useState } from "react";
import { HELP_CONTENT, HELP_TABS, type HelpTabKey } from "./helpContent";
import { Markdown } from "./Markdown";

function TabButton(props: { active: boolean; title: string; onClick: () => void }) {
  return (
    <button
      onClick={props.onClick}
      className={[
        "w-full rounded-lg px-3 py-2 text-left text-sm",
        props.active
          ? "bg-indigo-600/20 text-indigo-100 border border-indigo-700/60"
          : "bg-slate-950 text-slate-200 border border-slate-800 hover:bg-slate-900",
      ].join(" ")}
    >
      {props.title}
    </button>
  );
}

export function HelpModal(props: { open: boolean; onClose: () => void }) {
  const [tab, setTab] = useState<HelpTabKey>("welcome");

  const content = useMemo(() => HELP_CONTENT[tab], [tab]);

  if (!props.open) return null;

  return (
    <div className="fixed inset-0 z-50">
      <div className="absolute inset-0 bg-black/60" onClick={props.onClose} />

      <div className="absolute inset-0 flex items-center justify-center p-4">
        <div className="w-full max-w-6xl overflow-hidden rounded-2xl border border-slate-800 bg-slate-950 shadow-2xl">
          <div className="flex items-center justify-between border-b border-slate-800 px-5 py-4">
            <div>
              <div className="text-sm font-semibold">Welcome / Guide</div>
              <div className="mt-1 text-xs text-slate-400">
                End-to-end architecture, usage, and “what does this mean?” reference.
              </div>
            </div>
            <button
              onClick={props.onClose}
              className="rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-200 hover:bg-slate-900"
            >
              Close
            </button>
          </div>

          <div className="grid grid-cols-1 gap-0 lg:grid-cols-12">
            <aside className="border-b border-slate-800 p-4 lg:col-span-3 lg:border-b-0 lg:border-r">
              <div className="space-y-2">
                {HELP_TABS.map((t) => (
                  <TabButton key={t.key} title={t.title} active={tab === t.key} onClick={() => setTab(t.key)} />
                ))}
              </div>
            </aside>

            <section className="max-h-[80vh] overflow-auto p-6 lg:col-span-9">
              <Markdown markdown={content} />
              <div className="mt-6 rounded-xl border border-slate-800 bg-slate-950/60 p-4 text-xs text-slate-400">
                Source references: <span className="font-mono">docs/architecture.md</span>,{" "}
                <span className="font-mono">docs/glossary.md</span>,{" "}
                <span className="font-mono">docs/generated/non_ml_wav_feature_spec.md</span>
              </div>
            </section>
          </div>
        </div>
      </div>
    </div>
  );
}


