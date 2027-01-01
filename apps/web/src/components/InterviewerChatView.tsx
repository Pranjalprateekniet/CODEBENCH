"use client";

import { useEffect, useRef } from "react";
import type { InterviewSession } from "@/lib/interviewApi";

const PHASE_STYLES: Record<string, string> = {
  clarify: "border-sky-500/40 bg-sky-500/10 text-sky-300",
  approach: "border-indigo-500/40 bg-indigo-500/10 text-indigo-300",
  code: "border-amber-500/40 bg-amber-500/10 text-amber-300",
  complexity: "border-purple-500/40 bg-purple-500/10 text-purple-300",
  twist: "border-pink-500/40 bg-pink-500/10 text-pink-300",
  completed: "border-emerald-500/40 bg-emerald-500/10 text-emerald-300",
};

interface InterviewerChatViewProps {
  session: InterviewSession;
  draft: string;
  sending: boolean;
  error: string | null;
  onDraftChange: (value: string) => void;
  onSend: () => void;
  onReset: () => void;
}

export function InterviewerChatView({
  session,
  draft,
  sending,
  error,
  onDraftChange,
  onSend,
  onReset,
}: InterviewerChatViewProps) {
  const bottomRef = useRef<HTMLDivElement | null>(null);
  const isCompleted = session.status !== "active" || session.phase === "completed";
  const confidence = session.profile_match?.confidence_score;
  const isFallback = Boolean(session.profile_match?.is_fallback);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [session.turns.length, sending]);

  function handleKeyDown(ev: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (ev.key === "Enter" && !ev.shiftKey) {
      ev.preventDefault();
      if (!sending && !isCompleted && draft.trim()) {
        onSend();
      }
    }
  }

  return (
    <div className="flex h-full flex-col">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-neutral-800 bg-neutral-900/50 px-4 py-2.5 text-xs">
        <div className="flex flex-wrap items-center gap-2">
          <span
            className={`rounded border px-2 py-0.5 font-medium capitalize ${
              PHASE_STYLES[session.phase] ?? "border-neutral-700 bg-neutral-800 text-neutral-300"
            }`}
          >
            {session.phase}
          </span>
          <span className="text-neutral-400">Hints: {session.hint_level}</span>
          {confidence !== undefined && (
            <span
              className={`rounded border px-1.5 py-0.5 text-[11px] ${
                isFallback
                  ? "border-amber-500/30 bg-amber-500/10 text-amber-300"
                  : "border-neutral-700 bg-neutral-800 text-neutral-300"
              }`}
              title={session.profile_match?.source_provenance ?? "profile"}
            >
              {isFallback ? "Baseline" : "Matched"} ({Math.round(confidence * 100)}%)
            </span>
          )}
        </div>
        <button
          type="button"
          onClick={onReset}
          className="rounded border border-neutral-700 px-2 py-1 text-neutral-300 transition hover:bg-neutral-800"
        >
          New Interview
        </button>
      </div>

      <div className="min-h-0 flex-1 space-y-3 overflow-y-auto px-4 py-3 text-sm">
        {session.turns.map((turn) => {
          const isCandidate = turn.speaker === "candidate";
          const isSystem = turn.speaker === "system";
          return (
            <div
              key={turn.turn_index}
              className={`rounded-lg border p-3 ${
                isCandidate
                  ? "ml-6 border-sky-500/30 bg-sky-500/10 text-neutral-100"
                  : isSystem
                    ? "border-neutral-800 bg-neutral-900/60 text-xs text-neutral-400"
                    : "mr-4 border-neutral-800 bg-neutral-900 text-neutral-200"
              }`}
            >
              <div className="mb-1 flex items-center justify-between text-[11px] uppercase tracking-wide text-neutral-400">
                <span>{turn.speaker}</span>
                <span>{turn.phase}</span>
              </div>
              <p className="whitespace-pre-wrap leading-relaxed">{turn.content}</p>
            </div>
          );
        })}
        {sending && (
          <div className="mr-4 rounded-lg border border-neutral-800 bg-neutral-900/70 p-3 text-xs text-neutral-400">
            Interviewer is thinking...
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {error && (
        <div className="mx-4 mb-2 rounded border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-300">
          {error}
        </div>
      )}

      {isCompleted ? (
        <div className="flex items-center justify-between gap-3 border-t border-neutral-800 bg-emerald-500/10 px-4 py-3 text-xs text-emerald-200">
          <span>Interview completed! Great work.</span>
          <button
            type="button"
            onClick={onReset}
            className="rounded-md border border-emerald-500/40 bg-emerald-600/20 px-3 py-1.5 font-medium text-emerald-200 transition hover:bg-emerald-600/30"
          >
            Start New Interview
          </button>
        </div>
      ) : (
        <div className="border-t border-neutral-800 bg-neutral-900/40 p-3">
          <div className="flex gap-2">
            <textarea
              rows={2}
              value={draft}
              disabled={sending}
              onChange={(e) => onDraftChange(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask a clarifying question or explain your approach... (Enter to send)"
              className="min-h-[56px] flex-1 resize-none rounded-md border border-neutral-800 bg-neutral-950 px-3 py-2 text-sm text-neutral-100 placeholder:text-neutral-500 focus:border-neutral-600 focus:outline-none disabled:opacity-50"
            />
            <button
              type="button"
              disabled={sending || !draft.trim()}
              onClick={onSend}
              className="self-end rounded-md border border-sky-500/40 bg-sky-600/20 px-3.5 py-2 text-xs font-medium text-sky-200 transition hover:bg-sky-600/30 disabled:opacity-50"
            >
              {sending ? "Sending..." : "Send"}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

