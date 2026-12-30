"use client";

import dynamic from "next/dynamic";
import { useRef, useState } from "react";
import {
  ExecutionResultsPanel,
  type MonacoApiRef,
  type MonacoEditorRef,
  applyMonacoMarkers,
} from "@/components/ExecutionResultsPanel";
import { type LanguageId, type RunResponse, type SubmitResponse, runCode, submitCode } from "@/lib/api";
import { type SaveStatus, useDraftAutosave } from "@/lib/useDraftAutosave";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center text-sm text-neutral-500">
      Loading editor...
    </div>
  ),
});

const LANGUAGES: { id: LanguageId; label: string }[] = [
  { id: "java", label: "Java" },
  { id: "python", label: "Python" },
  { id: "cpp", label: "C++" },
];

const STATUS_TEXT: Record<SaveStatus, string> = {
  idle: "", saving: "Saving...", saved: "Saved", error: "Save failed",
};

export function CodeEditorPane({
  slug,
  starterCode,
}: {
  slug: string;
  starterCode: Record<LanguageId, string>;
}) {
  const [language, setLanguage] = useState<LanguageId>("java");
  const { buffers, saveStatus, updateCode, resetLanguage } = useDraftAutosave(slug, starterCode);
  const [busyLabel, setBusyLabel] = useState<string | null>(null);
  const [runResult, setRunResult] = useState<RunResponse | null>(null);
  const [submitResult, setSubmitResult] = useState<SubmitResponse | null>(null);
  const [execError, setExecError] = useState<string | null>(null);
  const inFlightRef = useRef(false);
  const editorRef = useRef<MonacoEditorRef | null>(null);
  const monacoRef = useRef<MonacoApiRef | null>(null);

  function handleCodeChange(value: string | undefined) {
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    updateCode(language, value ?? "");
  }

  function handleReset() {
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    resetLanguage(language);
  }

  async function handleRun() {
    if (inFlightRef.current) return;
    inFlightRef.current = true;
    setBusyLabel("Queued / Running...");
    setRunResult(null);
    setSubmitResult(null);
    setExecError(null);
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    try {
      const res = await runCode(slug, language, buffers[language] ?? "");
      setRunResult(res);
      applyMonacoMarkers(editorRef.current, monacoRef.current, res.markers ?? []);
    } catch (err) {
      setExecError(err instanceof Error ? err.message : "Run request failed");
    } finally {
      inFlightRef.current = false;
      setBusyLabel(null);
    }
  }

  async function handleSubmit() {
    if (inFlightRef.current) return;
    inFlightRef.current = true;
    setBusyLabel("Queued / Submitting...");
    setRunResult(null);
    setSubmitResult(null);
    setExecError(null);
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    try {
      const res = await submitCode(slug, language, buffers[language] ?? "");
      setSubmitResult(res);
      applyMonacoMarkers(editorRef.current, monacoRef.current, res.error_markers ?? []);
    } catch (err) {
      setExecError(err instanceof Error ? err.message : "Submit request failed");
    } finally {
      inFlightRef.current = false;
      setBusyLabel(null);
    }
  }

  return (
    <div className="flex h-full flex-col bg-neutral-950">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-neutral-800 bg-neutral-900/60 px-4 py-2">
        <div className="flex items-center gap-2">
          <select
            aria-label="Language"
            value={language}
            onChange={(e) => {
              applyMonacoMarkers(editorRef.current, monacoRef.current, []);
              setLanguage(e.target.value as LanguageId);
            }}
            className="rounded-md border border-neutral-700 bg-neutral-900 px-2.5 py-1 text-xs font-medium text-neutral-100 focus:border-neutral-500 focus:outline-none"
          >
            {LANGUAGES.map((lang) => (
              <option key={lang.id} value={lang.id}>{lang.label}</option>
            ))}
          </select>
          <button
            type="button"
            onClick={handleReset}
            className="rounded-md border border-neutral-800 px-2.5 py-1 text-xs text-neutral-300 transition hover:bg-neutral-800"
          >
            Reset
          </button>
          {saveStatus !== "idle" && (
            <span className={`text-xs ${saveStatus === "error" ? "text-rose-400" : "text-neutral-400"}`}>
              {STATUS_TEXT[saveStatus]}
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => void handleRun()}
            disabled={busyLabel !== null}
            className="rounded-md border border-neutral-700 bg-neutral-800 px-3 py-1 text-xs font-medium text-neutral-100 transition hover:bg-neutral-700 disabled:opacity-50"
          >
            Run
          </button>
          <button
            type="button"
            onClick={() => void handleSubmit()}
            disabled={busyLabel !== null}
            className="rounded-md border border-emerald-500/40 bg-emerald-600/20 px-3 py-1 text-xs font-medium text-emerald-200 transition hover:bg-emerald-600/30 disabled:opacity-50"
          >
            Submit
          </button>
        </div>
      </div>
      <div className="min-h-0 flex-1">
        <MonacoEditor
          height="100%"
          theme="vs-dark"
          language={language}
          value={buffers[language] ?? ""}
          onChange={handleCodeChange}
          onMount={(editor, monaco) => {
            editorRef.current = editor as MonacoEditorRef;
            monacoRef.current = monaco as unknown as MonacoApiRef;
          }}
          options={{ fontSize: 14, minimap: { enabled: false }, scrollBeyondLastLine: false, automaticLayout: true, tabSize: 4 }}
        />
      </div>
      <ExecutionResultsPanel
        result={runResult}
        submitResult={submitResult}
        error={execError}
        busyLabel={busyLabel}
      />
    </div>
  );
}
