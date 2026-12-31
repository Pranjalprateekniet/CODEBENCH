"use client";

import { useState } from "react";
import { SubmitSummaryCard } from "@/components/SubmitSummaryCard";
import type {
  ErrorMarker, JobStatus, QuestionExample, RunResponse, SubmitResponse, SubmitVerdict,
} from "@/lib/api";

export interface MonacoEditorRef { getModel: () => unknown }
export interface MonacoApiRef {
  MarkerSeverity: { Error: number };
  editor: { setModelMarkers: (model: unknown, owner: string, markers: unknown[]) => void };
}

export function applyMonacoMarkers(
  editor: MonacoEditorRef | null,
  monaco: MonacoApiRef | null,
  markers: ErrorMarker[],
): void {
  const model = editor?.getModel();
  if (!model || !monaco) return;
  monaco.editor.setModelMarkers(
    model,
    "codebench",
    markers.map((m) => ({
      startLineNumber: Math.max(1, m.line), startColumn: 1,
      endLineNumber: Math.max(1, m.line), endColumn: 120,
      message: m.message, severity: monaco.MarkerSeverity.Error,
    })),
  );
}

const VERDICT_STYLE: Record<SubmitVerdict, string> = {
  Accepted: "border-emerald-500/40 bg-emerald-500/10 text-emerald-300",
  "Wrong Answer": "border-rose-500/40 bg-rose-500/10 text-rose-300",
  "Compilation Error": "border-amber-500/40 bg-amber-500/10 text-amber-300",
  "Runtime Error": "border-rose-500/40 bg-rose-500/10 text-rose-300",
  "Time Limit Exceeded": "border-amber-500/40 bg-amber-500/10 text-amber-300",
  "Memory Limit Exceeded": "border-amber-500/40 bg-amber-500/10 text-amber-300",
  "Internal Error": "border-neutral-600 bg-neutral-800 text-neutral-300",
};

const fmt = (v: unknown): string => (typeof v === "string" ? v : JSON.stringify(v));

function PointingHandIcon() {
  return (
    <svg viewBox="0 0 16 16" aria-hidden="true" fill="currentColor" className="h-3 w-3 shrink-0 opacity-70 transition-opacity group-hover:opacity-100 motion-safe:transition-transform motion-safe:group-hover:translate-x-0.5 motion-reduce:transform-none">
      <path d="M9.5 2.5a1 1 0 0 1 1 1v3.2h2.2a1.3 1.3 0 0 1 1.3 1.3v.5a4 4 0 0 1-4 4H7.4a3 3 0 0 1-2.3-1.1L3.3 9.2a1 1 0 0 1 1.5-1.3L6 9.3V3.5a1 1 0 0 1 1-1h2.5z" />
    </svg>
  );
}

function CasePill({ label, active, toneClass, onClick }: {
  label: string; active: boolean; toneClass?: string; onClick: () => void;
}) {
  return (
    <button
      type="button" onClick={onClick}
      className={`group inline-flex items-center gap-1.5 rounded border px-2.5 py-1 font-mono transition hover:border-sky-500/50 hover:bg-neutral-800/80 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-sky-400 ${
        active ? "border-neutral-500 bg-neutral-800 text-neutral-100" : "border-neutral-800 bg-neutral-950 text-neutral-400"
      } ${toneClass ?? ""}`}
    >
      <PointingHandIcon />
      <span>{label}</span>
    </button>
  );
}

function StagedProgress({ mode, status }: { mode: "run" | "submit"; status: JobStatus | null }) {
  const stages = ["Compiling", mode === "submit" ? "Running Private Test Cases" : "Running Public Test Cases", "Verdict"];
  const activeIdx = status === "completed" || status === "failed" ? 2 : status === "running" ? 1 : 0;
  return (
    <div className="space-y-2 py-2" aria-live="polite">
      <div className="flex flex-wrap items-center gap-2">
        {stages.map((label, idx) => {
          const done = idx < activeIdx;
          const active = idx === activeIdx;
          const tone = done ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-300" : active ? "border-sky-500/50 bg-sky-500/15 text-sky-200 motion-safe:animate-pulse motion-reduce:animate-none" : "border-neutral-800 bg-neutral-950 text-neutral-500";
          return (
            <span key={label} className={`rounded-full border px-2.5 py-1 text-[11px] font-medium ${tone}`}>
              {done ? `✓ ${label}` : `${idx + 1}. ${label}`}
            </span>
          );
        })}
      </div>
      <div className="h-1 w-full overflow-hidden rounded-full bg-neutral-800">
        <div className="h-full bg-sky-400 transition-all duration-300 motion-reduce:transition-none" style={{ width: activeIdx === 0 ? "33%" : activeIdx === 1 ? "72%" : "100%" }} />
      </div>
    </div>
  );
}

export function ExecutionResultsPanel({
  slug, examples, result, submitResult, error, execMode, jobStatus,
  activeTab, onTabChange, collapsed, onToggleCollapse, heightPx,
}: {
  slug: string; examples: QuestionExample[]; result: RunResponse | null;
  submitResult: SubmitResponse | null; error: string | null;
  execMode: "run" | "submit" | null; jobStatus: JobStatus | null;
  activeTab: "testcase" | "result"; onTabChange: (tab: "testcase" | "result") => void;
  collapsed: boolean; onToggleCollapse: () => void; heightPx: number;
}) {
  const [caseIdx, setCaseIdx] = useState(0);
  const active = submitResult ?? result;
  const busy = execMode !== null && !active && !error;
  const runCases = result?.cases ?? [];
  const count = runCases.length || examples.length;
  const idx = count > 0 ? Math.min(caseIdx, count - 1) : 0;

  return (
    <div className="border-t border-neutral-800 bg-neutral-900/80 text-xs">
      <div className="flex items-center justify-between border-b border-neutral-800 px-3 py-1.5">
        <div className="flex items-center gap-1">
          {(["testcase", "result"] as const).map((tab) => (
            <button
              key={tab} type="button"
              onClick={() => { onTabChange(tab); if (collapsed) onToggleCollapse(); }}
              className={`rounded px-2.5 py-1 font-medium transition ${activeTab === tab ? "bg-neutral-800 text-neutral-100" : "text-neutral-400 hover:text-neutral-200"}`}
            >
              {tab === "testcase" ? "Testcase" : "Test Result"}
            </button>
          ))}
        </div>
        <button type="button" onClick={onToggleCollapse} className="rounded px-2 py-0.5 text-neutral-400 transition hover:bg-neutral-800 hover:text-neutral-200">
          {collapsed ? "Expand" : "Collapse"}
        </button>
      </div>
      {!collapsed && (
        <div style={{ height: `${heightPx}px` }} className="overflow-y-auto px-4 py-3">
          {activeTab === "testcase" && (count === 0 ? <p className="text-neutral-500">No sample testcases available.</p> : (
            <div className="space-y-2.5">
              <div className="flex flex-wrap gap-1.5">
                {Array.from({ length: count }, (_, i) => (
                  <CasePill key={i} label={`Case ${i + 1}`} active={idx === i} onClick={() => setCaseIdx(i)} />
                ))}
              </div>
              <div className="space-y-1.5 rounded border border-neutral-800 bg-neutral-950 p-2.5 font-mono text-neutral-300">
                <p><span className="text-neutral-500">Input: </span>{runCases[idx] ? fmt(runCases[idx].input) : examples[idx].input}</p>
                <p><span className="text-neutral-500">Expected: </span>{runCases[idx] ? fmt(runCases[idx].expected) : examples[idx].output}</p>
              </div>
            </div>
          ))}
          {activeTab === "result" && (
            busy ? <StagedProgress mode={execMode} status={jobStatus} /> :
            error ? <p className="text-rose-400">{error}</p> :
            !active ? <p className="text-neutral-500">Run or Submit your code to see results.</p> :
            submitResult ? <SubmitSummaryCard slug={slug} submitResult={submitResult} /> : (
              <div className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className={`rounded border px-2 py-0.5 font-semibold ${VERDICT_STYLE[result!.verdict]}`}>{result!.verdict}</span>
                  <span className="text-neutral-400">
                    {result!.passed}/{result!.total} public passed
                    {result!.time_ms != null ? ` · ${result!.time_ms} ms` : ""}
                    {result!.memory_kb != null ? ` · ${Math.round(result!.memory_kb / 1024)} MB` : ""}
                  </span>
                </div>
                {result!.compile_error && <pre className="whitespace-pre-wrap rounded border border-amber-500/30 bg-neutral-950 p-2 font-mono text-amber-200">{result!.compile_error}</pre>}
                {result!.stderr && <pre className="whitespace-pre-wrap rounded border border-rose-500/30 bg-neutral-950 p-2 font-mono text-rose-200">{result!.stderr}</pre>}
                {runCases.length > 0 && (
                  <div className="space-y-2">
                    <div className="flex flex-wrap gap-1.5">
                      {runCases.map((c, i) => (
                        <CasePill key={c.ordinal} label={`Case ${i + 1}`} active={idx === i} toneClass={c.passed ? "text-emerald-300" : "text-rose-300"} onClick={() => setCaseIdx(i)} />
                      ))}
                    </div>
                    <div className="space-y-1 rounded border border-neutral-800 bg-neutral-950 p-2.5 font-mono text-neutral-300">
                      <p><span className="text-neutral-500">Input: </span>{fmt(runCases[idx].input)}</p>
                      <p><span className="text-neutral-500">Expected: </span>{fmt(runCases[idx].expected)}</p>
                      <p><span className="text-neutral-500">Actual: </span>{fmt(runCases[idx].actual)}</p>
                    </div>
                  </div>
                )}
                {result!.stdout && <pre className="whitespace-pre-wrap rounded border border-neutral-800 bg-neutral-950 p-2 font-mono text-neutral-300">{result!.stdout}</pre>}
              </div>
            )
          )}
        </div>
      )}
    </div>
  );
}
