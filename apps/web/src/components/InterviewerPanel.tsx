"use client";

import { useEffect, useRef, useState } from "react";
import { InterviewerChatView } from "@/components/InterviewerChatView";
import type { Difficulty, LanguageId } from "@/lib/api";
import {
  type InterviewSession,
  InterviewApiError,
  createInterview,
  getInterview,
  sendInterviewTurn,
} from "@/lib/interviewApi";

export interface EditorSnapshot {
  language: LanguageId;
  candidateCode: string;
  latestVerdict: string | null;
}

interface InterviewerPanelProps {
  questionSlug: string;
  defaultDifficulty: Difficulty;
  topics: string[];
  getEditorSnapshot: () => EditorSnapshot;
}

const storageKey = (slug: string) => `codebench:interview:${slug}`;
const INPUT_CLS =
  "w-full rounded-md border border-neutral-800 bg-neutral-900 px-3 py-1.5 text-neutral-100 focus:border-neutral-600 focus:outline-none";

export function InterviewerPanel({
  questionSlug, defaultDifficulty, topics, getEditorSnapshot,
}: InterviewerPanelProps) {
  const [companySlug, setCompanySlug] = useState("generic");
  const [roleSlug, setRoleSlug] = useState("sde-1");
  const [difficulty, setDifficulty] = useState<Difficulty>(defaultDifficulty);
  const [targetTopic, setTargetTopic] = useState(topics[0] ?? "");
  const [session, setSession] = useState<InterviewSession | null>(null);
  const [restoring, setRestoring] = useState(true);
  const [starting, setStarting] = useState(false);
  const [sending, setSending] = useState(false);
  const [draft, setDraft] = useState("");
  const [error, setError] = useState<string | null>(null);
  const inFlightRef = useRef(false);

  useEffect(() => {
    setDifficulty(defaultDifficulty);
    setTargetTopic(topics[0] ?? "");
  }, [defaultDifficulty, topics, questionSlug]);

  useEffect(() => {
    let active = true;
    const raw = window.sessionStorage.getItem(storageKey(questionSlug));
    const savedId = raw ? Number(raw) : NaN;
    if (!Number.isInteger(savedId) || savedId <= 0) {
      setSession(null);
      setRestoring(false);
      return;
    }
    setRestoring(true);
    getInterview(savedId)
      .then((data) => { if (active) setSession(data); })
      .catch((err: unknown) => {
        if (!active) return;
        if (err instanceof InterviewApiError && err.status === 404) {
          window.sessionStorage.removeItem(storageKey(questionSlug));
          setSession(null);
        } else {
          setError(err instanceof Error ? err.message : "Failed to restore interview");
        }
      })
      .finally(() => { if (active) setRestoring(false); });
    return () => { active = false; };
  }, [questionSlug]);

  async function handleStart(ev: React.FormEvent) {
    ev.preventDefault();
    if (inFlightRef.current) return;
    inFlightRef.current = true;
    setStarting(true);
    setError(null);
    try {
      const created = await createInterview({
        company_slug: companySlug.trim() || "generic",
        role_slug: roleSlug.trim() || "sde-1",
        difficulty,
        target_topic: targetTopic.trim() || null,
        question_slug: questionSlug,
      });
      window.sessionStorage.setItem(storageKey(questionSlug), String(created.id));
      setSession(created);
      setDraft("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start interview");
    } finally {
      inFlightRef.current = false;
      setStarting(false);
    }
  }

  async function handleSend() {
    if (!session || inFlightRef.current || !draft.trim()) return;
    inFlightRef.current = true;
    setSending(true);
    setError(null);
    const snap = getEditorSnapshot();
    try {
      const res = await sendInterviewTurn(session.id, {
        message: draft.trim(),
        language: snap.language,
        candidate_code: snap.candidateCode,
        latest_verdict: snap.latestVerdict,
      });
      setSession((prev) =>
        prev
          ? {
              ...prev, phase: res.phase, status: res.status, hint_level: res.hint_level,
              turns: [...prev.turns, res.candidate_turn, res.interviewer_turn],
            }
          : prev,
      );
      setDraft("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send message");
    } finally {
      inFlightRef.current = false;
      setSending(false);
    }
  }

  function handleReset() {
    window.sessionStorage.removeItem(storageKey(questionSlug));
    setSession(null);
    setDraft("");
    setError(null);
  }

  if (restoring) {
    return (
      <div className="flex h-full items-center justify-center text-xs text-neutral-400">
        Restoring interview session...
      </div>
    );
  }

  if (session) {
    return (
      <InterviewerChatView
        session={session} draft={draft} sending={sending} error={error}
        onDraftChange={setDraft} onSend={() => void handleSend()} onReset={handleReset}
      />
    );
  }

  return (
    <form onSubmit={(e) => void handleStart(e)} className="space-y-4 p-5 text-sm">
      <div>
        <h2 className="text-base font-semibold text-neutral-100">AI Mock Interview</h2>
        <p className="mt-1 text-xs text-neutral-400">
          Practice clarifying requirements, discussing trade-offs, and coding with an AI interviewer.
        </p>
      </div>
      <div className="space-y-3">
        <label className="block space-y-1 text-xs">
          <span className="text-neutral-400">Company</span>
          <input value={companySlug} onChange={(e) => setCompanySlug(e.target.value)} className={INPUT_CLS} />
        </label>
        <label className="block space-y-1 text-xs">
          <span className="text-neutral-400">Role</span>
          <input value={roleSlug} onChange={(e) => setRoleSlug(e.target.value)} className={INPUT_CLS} />
        </label>
        <label className="block space-y-1 text-xs">
          <span className="text-neutral-400">Difficulty</span>
          <select value={difficulty} onChange={(e) => setDifficulty(e.target.value as Difficulty)} className={INPUT_CLS}>
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
        </label>
        <label className="block space-y-1 text-xs">
          <span className="text-neutral-400">Target Topic (optional)</span>
          <input
            value={targetTopic} onChange={(e) => setTargetTopic(e.target.value)}
            placeholder="e.g. arrays" className={INPUT_CLS}
          />
        </label>
      </div>
      {error && (
        <div className="rounded border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-300">
          {error}
        </div>
      )}
      <button
        type="submit" disabled={starting}
        className="w-full rounded-md border border-sky-500/40 bg-sky-600/20 px-4 py-2 text-xs font-medium text-sky-200 transition hover:bg-sky-600/30 disabled:opacity-50"
      >
        {starting ? "Starting..." : "Start Mock Interview"}
      </button>
    </form>
  );
}
