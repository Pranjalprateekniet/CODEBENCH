"use client";

import dynamic from "next/dynamic";
import { useEffect, useRef, useState } from "react";
import {
  ExecutionResultsPanel,
  type MonacoApiRef,
  type MonacoEditorRef,
  applyMonacoMarkers,
} from "@/components/ExecutionResultsPanel";
import {
  type JobStatus, type LanguageId, type QuestionExample,
  type RunResponse, type SubmitResponse, runCode, submitCode,
} from "@/lib/api";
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
  slug, starterCode, examples = [], onEditorStateChange, onExecutionVerdict,
}: {
  slug: string; starterCode: Record<LanguageId, string>; examples?: QuestionExample[];
  onEditorStateChange?: (language: LanguageId, code: string) => void;
  onExecutionVerdict?: (verdict: string) => void;
}) {
  const [language, setLanguage] = useState<LanguageId>("java");
  const { buffers, saveStatus, updateCode, resetLanguage } = useDraftAutosave(slug, starterCode);
  const [execMode, setExecMode] = useState<"run" | "submit" | null>(null);
  const [jobStatus, setJobStatus] = useState<JobStatus | null>(null);
  const [activeTab, setActiveTab] = useState<"testcase" | "result">("testcase");
  const [collapsed, setCollapsed] = useState(false);
  const [drawerHeight, setDrawerHeight] = useState(210);
  const [runResult, setRunResult] = useState<RunResponse | null>(null);
  const [submitResult, setSubmitResult] = useState<SubmitResponse | null>(null);
  const [execError, setExecError] = useState<string | null>(null);
  const inFlightRef = useRef(false);
  const paneRef = useRef<HTMLDivElement | null>(null);
  const editorRef = useRef<MonacoEditorRef | null>(null);
  const monacoRef = useRef<MonacoApiRef | null>(null);
  const currentCode = buffers[language] ?? "";

  useEffect(() => {
    onEditorStateChange?.(language, currentCode);
  }, [language, currentCode, onEditorStateChange]);

  function startDrawerResize(ev: React.PointerEvent<HTMLDivElement>) {
    ev.currentTarget.setPointerCapture(ev.pointerId);
    const startY = ev.clientY;
    const startH = drawerHeight;
    const maxH = Math.max(140, Math.floor((paneRef.current?.clientHeight ?? 600) * 0.65));

    function onMove(moveEv: PointerEvent) {
      const next = Math.min(maxH, Math.max(140, startH + (startY - moveEv.clientY)));
      setDrawerHeight(next);
      if (collapsed) setCollapsed(false);
    }
    function onUp() {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
    }
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  }

  function handleCodeChange(value: string | undefined) {
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    updateCode(language, value ?? "");
  }

  function handleReset() {
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    resetLanguage(language);
  }

  async function execute(mode: "run" | "submit") {
    if (inFlightRef.current) return;
    inFlightRef.current = true;
    setExecMode(mode);
    setJobStatus("queued");
    setActiveTab("result");
    setCollapsed(false);
    setRunResult(null);
    setSubmitResult(null);
    setExecError(null);
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    try {
      if (mode === "run") {
        const res = await runCode(slug, language, buffers[language] ?? "", setJobStatus);
        setRunResult(res);
        onExecutionVerdict?.(res.verdict);
        applyMonacoMarkers(editorRef.current, monacoRef.current, res.markers ?? []);
      } else {
        const res = await submitCode(slug, language, buffers[language] ?? "", setJobStatus);
        setSubmitResult(res);
        onExecutionVerdict?.(res.verdict);
        applyMonacoMarkers(editorRef.current, monacoRef.current, res.error_markers ?? []);
      }
    } catch (err) {
      setExecError(err instanceof Error ? err.message : "Execution request failed");
    } finally {
      inFlightRef.current = false;
      setExecMode(null);
    }
  }

  return (
    <div ref={paneRef} className="flex h-full flex-col bg-neutral-950">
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
            {LANGUAGES.map((lang) => <option key={lang.id} value={lang.id}>{lang.label}</option>)}
          </select>
          <button
            type="button" onClick={handleReset}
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
            type="button" onClick={() => void execute("run")} disabled={execMode !== null}
            className="rounded-md border border-neutral-700 bg-neutral-800 px-3 py-1 text-xs font-medium text-neutral-100 transition hover:bg-neutral-700 disabled:opacity-50"
          >
            Run
          </button>
          <button
            type="button" onClick={() => void execute("submit")} disabled={execMode !== null}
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
      <div
        role="separator" aria-orientation="horizontal" aria-label="Resize results drawer"
        onPointerDown={startDrawerResize} onDoubleClick={() => setCollapsed((v) => !v)}
        className="h-1.5 shrink-0 cursor-row-resize bg-neutral-900 transition hover:bg-neutral-700"
      />
      <ExecutionResultsPanel
        slug={slug} examples={examples} result={runResult} submitResult={submitResult}
        error={execError} execMode={execMode} jobStatus={jobStatus}
        activeTab={activeTab} onTabChange={setActiveTab}
        collapsed={collapsed} onToggleCollapse={() => setCollapsed((v) => !v)}
        heightPx={drawerHeight}
      />
    </div>
  );
}
