"use client";

import { useEffect, useState } from "react";

function formatClock(totalSeconds: number): string {
  const mins = Math.floor(totalSeconds / 60)
    .toString()
    .padStart(2, "0");
  const secs = (totalSeconds % 60).toString().padStart(2, "0");
  return `${mins}:${secs}`;
}

export function TimerControls() {
  const [seconds, setSeconds] = useState(0);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!running) return;
    const id = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(id);
  }, [running]);

  return (
    <div className="flex items-center gap-2 rounded-lg border border-neutral-800 bg-neutral-900 px-2.5 py-1">
      <span className="font-mono text-sm tabular-nums text-neutral-100">
        {formatClock(seconds)}
      </span>
      <button
        type="button"
        onClick={() => setRunning((r) => !r)}
        className="rounded bg-neutral-800 px-2 py-0.5 text-xs font-medium text-neutral-200 transition hover:bg-neutral-700"
      >
        {running ? "Pause" : "Start"}
      </button>
      <button
        type="button"
        onClick={() => {
          setRunning(false);
          setSeconds(0);
        }}
        className="rounded px-2 py-0.5 text-xs text-neutral-400 transition hover:bg-neutral-800 hover:text-neutral-200"
      >
        Reset
      </button>
    </div>
  );
}

