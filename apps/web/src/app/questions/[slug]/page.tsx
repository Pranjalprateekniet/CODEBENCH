"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { CodeEditorPane } from "@/components/CodeEditorPane";
import { type EditorSnapshot, InterviewerPanel } from "@/components/InterviewerPanel";
import { ProblemPane } from "@/components/ProblemPane";
import { TimerControls } from "@/components/TimerControls";
import { type Difficulty, type LanguageId, type QuestionDetail, fetchQuestion } from "@/lib/api";

const DIFFICULTY_STYLES: Record<Difficulty, string> = {
  easy: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  medium: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  hard: "bg-rose-500/15 text-rose-300 border-rose-500/30",
};

export default function QuestionWorkspacePage() {
  const params = useParams<{ slug: string }>();
  const slug = params?.slug ?? "";
  const containerRef = useRef<HTMLDivElement>(null);

  const [question, setQuestion] = useState<QuestionDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [leftPercent, setLeftPercent] = useState(42);
  const [leftTab, setLeftTab] = useState<"problem" | "interviewer">("problem");
  const editorSnapshotRef = useRef<EditorSnapshot>({
    language: "java",
    candidateCode: "",
    latestVerdict: null,
  });

  const handleEditorStateChange = useCallback((language: LanguageId, candidateCode: string) => {
    editorSnapshotRef.current.language = language;
    editorSnapshotRef.current.candidateCode = candidateCode;
  }, []);

  const handleExecutionVerdict = useCallback((verdict: string) => {
    editorSnapshotRef.current.latestVerdict = verdict;
  }, []);

  const getEditorSnapshot = useCallback(() => editorSnapshotRef.current, []);

  useEffect(() => {
    if (!slug) return;
    let active = true;
    setError(null);
    fetchQuestion(slug)
      .then((data) => {
        if (active) setQuestion(data);
      })
      .catch((err: unknown) => {
        if (active) {
          setError(err instanceof Error ? err.message : "Failed to load question");
        }
      });
    return () => {
      active = false;
    };
  }, [slug]);

  function startResize() {
    function onPointerMove(ev: PointerEvent) {
      const rect = containerRef.current?.getBoundingClientRect();
      if (!rect || rect.width <= 0) return;
      const pct = ((ev.clientX - rect.left) / rect.width) * 100;
      setLeftPercent(Math.min(72, Math.max(25, pct)));
    }
    function onPointerUp() {
      window.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);
    }
    window.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
  }

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-neutral-950 text-neutral-100">
      <header className="flex items-center justify-between gap-4 border-b border-neutral-800 bg-neutral-900/70 px-4 py-2.5">
        <div className="flex min-w-0 items-center gap-3">
          <Link
            href="/"
            className="rounded-md border border-neutral-800 px-2.5 py-1 text-xs text-neutral-300 transition hover:bg-neutral-800"
          >
            ← Problems
          </Link>
          {question && (
            <>
              <h1 className="truncate text-sm font-semibold text-neutral-100">
                {question.title}
              </h1>
              <span
                className={`rounded-md border px-2 py-0.5 text-xs font-medium capitalize ${DIFFICULTY_STYLES[question.difficulty]}`}
              >
                {question.difficulty}
              </span>
            </>
          )}
        </div>
        <TimerControls />
      </header>

      {error && (
        <div className="m-6 rounded-lg border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      {!error && !question && (
        <div className="flex flex-1 items-center justify-center text-sm text-neutral-400">
          Loading workspace...
        </div>
      )}

      {!error && question && (
        <div ref={containerRef} className="flex min-h-0 flex-1 overflow-hidden">
          <aside
            style={{ width: `${leftPercent}%` }}
            className="flex h-full min-w-[280px] flex-col overflow-hidden border-r border-neutral-800 bg-neutral-950"
          >
            <div className="flex shrink-0 items-center gap-1 border-b border-neutral-800 bg-neutral-900/50 px-3 py-1.5 text-xs">
              {(["problem", "interviewer"] as const).map((tab) => (
                <button
                  key={tab}
                  type="button"
                  onClick={() => setLeftTab(tab)}
                  className={`rounded px-2.5 py-1 font-medium transition ${
                    leftTab === tab
                      ? "bg-neutral-800 text-neutral-100"
                      : "text-neutral-400 hover:text-neutral-200"
                  }`}
                >
                  {tab === "problem" ? "Problem" : "AI Interviewer"}
                </button>
              ))}
            </div>
            <div className={leftTab === "problem" ? "min-h-0 flex-1 overflow-hidden" : "hidden"}>
              <ProblemPane question={question} />
            </div>
            <div className={leftTab === "interviewer" ? "min-h-0 flex-1 overflow-hidden" : "hidden"}>
              <InterviewerPanel
                questionSlug={question.slug}
                defaultDifficulty={question.difficulty}
                topics={question.topics}
                getEditorSnapshot={getEditorSnapshot}
              />
            </div>
          </aside>

          <div
            role="separator"
            aria-orientation="vertical"
            onPointerDown={startResize}
            className="w-1.5 shrink-0 cursor-col-resize bg-neutral-900 transition hover:bg-neutral-700"
          />

          <section className="h-full min-w-[360px] flex-1 overflow-hidden">
            <CodeEditorPane
              slug={question.slug}
              starterCode={question.starter_code}
              examples={question.examples}
              onEditorStateChange={handleEditorStateChange}
              onExecutionVerdict={handleExecutionVerdict}
            />
          </section>
        </div>
      )}
    </div>
  );
}

