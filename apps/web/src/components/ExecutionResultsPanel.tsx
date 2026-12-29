"use client";

import type { ErrorMarker, RunResponse, SubmitResponse, SubmitVerdict } from "@/lib/api";

export interface MonacoEditorRef {
  getModel: () => unknown;
}

export interface MonacoApiRef {
  MarkerSeverity: { Error: number };
  editor: {
    setModelMarkers: (model: unknown, owner: string, markers: unknown[]) => void;
  };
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
      startLineNumber: Math.max(1, m.line),
      startColumn: 1,
      endLineNumber: Math.max(1, m.line),
      endColumn: 120,
      message: m.message,
      severity: monaco.MarkerSeverity.Error,
    })),
  );
}

const VERDICT_STYLE: Record<SubmitVerdict, string> = {
  Accepted: "text-emerald-300",
  "Wrong Answer": "text-rose-300",
  "Compilation Error": "text-amber-300",
  "Runtime Error": "text-rose-300",
  "Time Limit Exceeded": "text-amber-300",
  "Memory Limit Exceeded": "text-amber-300",
  "Internal Error": "text-neutral-300",
};

function fmt(val: unknown): string {
  return typeof val === "string" ? val : JSON.stringify(val);
}

export function ExecutionResultsPanel({
  result,
  submitResult,
  error,
  busyLabel,
}: {
  result: RunResponse | null;
  submitResult: SubmitResponse | null;
  error: string | null;
  busyLabel: string | null;
}) {
  if (!busyLabel && !error && !result && !submitResult) return null;

  const active = submitResult ?? result;
  const isSubmit = submitResult !== null;

  return (
    <div className="max-h-64 overflow-y-auto border-t border-neutral-800 bg-neutral-900/70 px-4 py-3 text-xs">
      {busyLabel && <p className="text-neutral-400">{busyLabel}</p>}
      {!busyLabel && error && <p className="text-rose-400">{error}</p>}
      {!busyLabel && active && (
        <div className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className={`font-semibold ${VERDICT_STYLE[active.verdict]}`}>
              {isSubmit ? `Submit: ${active.verdict}` : active.verdict}
            </span>
            <span className="text-neutral-400">
              {active.passed}/{active.total} {isSubmit ? "private" : "public"} passed
              {active.time_ms != null ? ` · ${active.time_ms} ms` : ""}
              {active.memory_kb != null ? ` · ${Math.round(active.memory_kb / 1024)} MB` : ""}
            </span>
          </div>

          {active.compile_error && (
            <pre className="whitespace-pre-wrap rounded border border-amber-500/30 bg-neutral-950 p-2 font-mono text-amber-200">
              {active.compile_error}
            </pre>
          )}

          {!isSubmit && result?.stderr && (
            <pre className="whitespace-pre-wrap rounded border border-rose-500/30 bg-neutral-950 p-2 font-mono text-rose-200">
              {result.stderr}
            </pre>
          )}
          {!isSubmit && result && result.cases.length > 0 && (
            <div className="space-y-2">
              {result.cases.map((c) => (
                <div
                  key={c.ordinal}
                  className="rounded border border-neutral-800 bg-neutral-950 p-2 font-mono"
                >
                  <p className={c.passed ? "text-emerald-400" : "text-rose-400"}>
                    Case {c.ordinal}: {c.passed ? "Passed" : "Failed"}
                  </p>
                  <p className="mt-1 text-neutral-300">Input: {fmt(c.input)}</p>
                  <p className="text-neutral-300">Expected: {fmt(c.expected)}</p>
                  <p className="text-neutral-300">Actual: {fmt(c.actual)}</p>
                </div>
              ))}
            </div>
          )}
          {!isSubmit && result?.stdout && (
            <div>
              <p className="mb-1 text-neutral-400">Stdout</p>
              <pre className="whitespace-pre-wrap rounded border border-neutral-800 bg-neutral-950 p-2 font-mono text-neutral-300">
                {result.stdout}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
