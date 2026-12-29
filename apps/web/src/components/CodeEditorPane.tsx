"use client";

import dynamic from "next/dynamic";
import { useEffect, useRef, useState } from "react";
import {
  ExecutionResultsPanel,
  type MonacoApiRef,
  type MonacoEditorRef,
  applyMonacoMarkers,
} from "@/components/ExecutionResultsPanel";
import { type LanguageId, type RunResponse, fetchDrafts, runCode, saveDraft } from "@/lib/api";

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

type SaveStatus = "idle" | "saving" | "saved" | "error";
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
  const [buffers, setBuffers] = useState<Record<LanguageId, string>>(() => ({
    java: starterCode.java ?? "",
    python: starterCode.python ?? "",
    cpp: starterCode.cpp ?? "",
  }));
  const [saveStatus, setSaveStatus] = useState<SaveStatus>("idle");
  const [running, setRunning] = useState(false);
  const [runResult, setRunResult] = useState<RunResponse | null>(null);
  const [runError, setRunError] = useState<string | null>(null);
  const timersRef = useRef<Partial<Record<LanguageId, ReturnType<typeof setTimeout>>>>({});
  const editorRef = useRef<MonacoEditorRef | null>(null);
  const monacoRef = useRef<MonacoApiRef | null>(null);

  useEffect(() => {
    let active = true;
    fetchDrafts(slug)
      .then((drafts) => {
        if (!active) return;
        setBuffers({
          java: drafts.java ?? starterCode.java ?? "",
          python: drafts.python ?? starterCode.python ?? "",
          cpp: drafts.cpp ?? starterCode.cpp ?? "",
        });
      })
      .catch(() => {});
    return () => {
      active = false;
      for (const timer of Object.values(timersRef.current)) {
        if (timer) clearTimeout(timer);
      }
      timersRef.current = {};
    };
  }, [slug, starterCode]);

  async function persistDraft(targetLang: LanguageId, code: string) {
    setSaveStatus("saving");
    try {
      await saveDraft(slug, targetLang, code);
      setSaveStatus("saved");
    } catch {
      setSaveStatus("error");
    }
  }

  function handleCodeChange(value: string | undefined) {
    const targetLang = language;
    const nextCode = value ?? "";
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    setBuffers((prev) => ({ ...prev, [targetLang]: nextCode }));
    const existing = timersRef.current[targetLang];
    if (existing) clearTimeout(existing);
    timersRef.current[targetLang] = setTimeout(() => {
      delete timersRef.current[targetLang];
      void persistDraft(targetLang, nextCode);
    }, 800);
  }

  function handleReset() {
    const targetLang = language;
    const starter = starterCode[targetLang] ?? "";
    const existing = timersRef.current[targetLang];
    if (existing) {
      clearTimeout(existing);
      delete timersRef.current[targetLang];
    }
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    setBuffers((prev) => ({ ...prev, [targetLang]: starter }));
    void persistDraft(targetLang, starter);
  }

  async function handleRun() {
    setRunning(true);
    setRunError(null);
    applyMonacoMarkers(editorRef.current, monacoRef.current, []);
    try {
      const res = await runCode(slug, language, buffers[language] ?? "");
      setRunResult(res);
      applyMonacoMarkers(editorRef.current, monacoRef.current, res.markers ?? []);
    } catch (err) {
      setRunResult(null);
      setRunError(err instanceof Error ? err.message : "Run request failed");
    } finally {
      setRunning(false);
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
            disabled={running}
            className="rounded-md border border-emerald-500/40 bg-emerald-600/20 px-3 py-1 text-xs font-medium text-emerald-200 transition hover:bg-emerald-600/30 disabled:opacity-50"
          >
            {running ? "Running..." : "Run"}
          </button>
          <button
            type="button"
            disabled
            title="Submit unlocks in P2-06"
            className="cursor-not-allowed rounded-md border border-neutral-800 bg-neutral-900 px-3 py-1 text-xs text-neutral-500"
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
      <ExecutionResultsPanel result={runResult} error={runError} running={running} />
    </div>
  );
}
