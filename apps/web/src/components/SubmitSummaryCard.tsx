"use client";

import { useState } from "react";
import type { SubmitResponse, SubmitVerdict } from "@/lib/api";

const VERDICT_TONE: Record<SubmitVerdict, { badge: string; bar: string }> = {
  Accepted: {
    badge: "border-emerald-500/40 bg-emerald-500/15 text-emerald-300",
    bar: "bg-emerald-400",
  },
  "Wrong Answer": {
    badge: "border-rose-500/40 bg-rose-500/15 text-rose-300",
    bar: "bg-rose-400",
  },
  "Compilation Error": {
    badge: "border-amber-500/40 bg-amber-500/15 text-amber-300",
    bar: "bg-amber-400",
  },
  "Runtime Error": {
    badge: "border-rose-500/40 bg-rose-500/15 text-rose-300",
    bar: "bg-rose-400",
  },
  "Time Limit Exceeded": {
    badge: "border-amber-500/40 bg-amber-500/15 text-amber-300",
    bar: "bg-amber-400",
  },
  "Memory Limit Exceeded": {
    badge: "border-amber-500/40 bg-amber-500/15 text-amber-300",
    bar: "bg-amber-400",
  },
  "Internal Error": {
    badge: "border-neutral-600 bg-neutral-800 text-neutral-300",
    bar: "bg-neutral-500",
  },
};

export function SubmitSummaryCard({
  slug,
  submitResult,
}: {
  slug: string;
  submitResult: SubmitResponse;
}) {
  const [copied, setCopied] = useState(false);
  const { verdict, passed, total, time_ms, memory_kb, compile_error } = submitResult;
  const accepted = verdict === "Accepted";
  const pct = total > 0 ? Math.round((passed / total) * 100) : 0;
  const tone = VERDICT_TONE[verdict];

  async function handleCopy() {
    const timePart = time_ms != null ? `, ${time_ms} ms` : "";
    const text = `CodeBench · ${slug} · ${verdict} (${passed}/${total} private${timePart})`;
    try {
      await navigator.clipboard?.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  }

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-1.5 text-[11px] text-neutral-400">
        <span>Test Case</span>
        <span aria-hidden="true">&gt;</span>
        <span className="rounded bg-neutral-800/70 px-1.5 py-0.5 text-neutral-400">Sample</span>
        <span aria-hidden="true">|</span>
        <span className="rounded border border-neutral-700 bg-neutral-800 px-1.5 py-0.5 font-medium text-neutral-100">
          Hidden
        </span>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className={`inline-flex items-center gap-1.5 rounded border px-2 py-0.5 font-semibold ${tone.badge}`}>
            {accepted ? (
              <svg viewBox="0 0 16 16" className="h-3.5 w-3.5 fill-current" aria-hidden="true">
                <path d="M6.5 11.2 3.3 8l1.1-1.1 2.1 2.1 5.1-5.1 1.1 1.1z" />
              </svg>
            ) : (
              <svg viewBox="0 0 16 16" className="h-3.5 w-3.5 fill-current" aria-hidden="true">
                <path d="M4.6 3.5 8 6.9l3.4-3.4 1.1 1.1L9.1 8l3.4 3.4-1.1 1.1L8 9.1l-3.4 3.4-1.1-1.1L6.9 8 3.5 4.6z" />
              </svg>
            )}
            {verdict}
          </span>
          <span className="font-mono text-neutral-200">
            Passed {passed}/{total}
          </span>
        </div>
        <div className="flex items-center gap-3 font-mono text-[11px] text-neutral-400">
          {time_ms != null && <span>Runtime: {time_ms} ms</span>}
          {memory_kb != null && <span>Memory: {Math.round(memory_kb / 1024)} MB</span>}
        </div>
      </div>

      <div className="h-1.5 w-full overflow-hidden rounded-full bg-neutral-800">
        <div
          className={`h-full transition-all duration-300 motion-reduce:transition-none ${tone.bar}`}
          style={{ width: `${pct}%` }}
        />
      </div>

      {accepted && (
        <div className="flex items-center justify-between gap-3 rounded-md border border-emerald-500/30 bg-emerald-500/10 px-3 py-2">
          <div>
            <p className="font-semibold text-emerald-200">Amazing work!</p>
            <p className="text-[11px] text-emerald-300/80">
              All {total} hidden test cases passed.
            </p>
          </div>
          <button
            type="button"
            onClick={() => void handleCopy()}
            className="rounded border border-emerald-500/40 bg-emerald-950/60 px-2.5 py-1 text-[11px] font-medium text-emerald-200 transition hover:bg-emerald-900/60"
          >
            {copied ? "Copied!" : "Copy Summary"}
          </button>
        </div>
      )}

      {compile_error && (
        <pre className="whitespace-pre-wrap rounded border border-amber-500/30 bg-neutral-950 p-2 font-mono text-amber-200">
          {compile_error}
        </pre>
      )}
    </div>
  );
}

