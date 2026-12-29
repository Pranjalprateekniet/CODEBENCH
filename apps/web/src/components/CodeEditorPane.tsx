"use client";

import dynamic from "next/dynamic";
import { useState } from "react";
import type { LanguageId } from "@/lib/api";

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

export function CodeEditorPane({
  starterCode,
}: {
  starterCode: Record<LanguageId, string>;
}) {
  const [language, setLanguage] = useState<LanguageId>("java");
  const [buffers, setBuffers] = useState<Record<LanguageId, string>>(() => ({
    java: starterCode.java ?? "",
    python: starterCode.python ?? "",
    cpp: starterCode.cpp ?? "",
  }));

  const currentCode = buffers[language] ?? "";

  function handleReset() {
    setBuffers((prev) => ({
      ...prev,
      [language]: starterCode[language] ?? "",
    }));
  }

  return (
    <div className="flex h-full flex-col bg-neutral-950">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-neutral-800 bg-neutral-900/60 px-4 py-2">
        <div className="flex items-center gap-2">
          <select
            aria-label="Language"
            value={language}
            onChange={(e) => setLanguage(e.target.value as LanguageId)}
            className="rounded-md border border-neutral-700 bg-neutral-900 px-2.5 py-1 text-xs font-medium text-neutral-100 focus:border-neutral-500 focus:outline-none"
          >
            {LANGUAGES.map((lang) => (
              <option key={lang.id} value={lang.id}>
                {lang.label}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={handleReset}
            className="rounded-md border border-neutral-800 px-2.5 py-1 text-xs text-neutral-300 transition hover:bg-neutral-800"
          >
            Reset
          </button>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled
            title="Code execution unlocks in Phase 2"
            className="cursor-not-allowed rounded-md border border-neutral-800 bg-neutral-900 px-3 py-1 text-xs text-neutral-500"
          >
            Run
          </button>
          <button
            type="button"
            disabled
            title="Code submission unlocks in Phase 2"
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
          value={currentCode}
          onChange={(value) =>
            setBuffers((prev) => ({ ...prev, [language]: value ?? "" }))
          }
          options={{
            fontSize: 14,
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: language === "java" || language === "cpp" ? 4 : 4,
          }}
        />
      </div>
    </div>
  );
}

