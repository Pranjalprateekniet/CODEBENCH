"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  type Difficulty,
  type QuestionSummary,
  type TopicItem,
  fetchQuestions,
  fetchTopics,
} from "@/lib/api";

const DIFFICULTY_STYLES: Record<Difficulty, string> = {
  easy: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  medium: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  hard: "bg-rose-500/15 text-rose-300 border-rose-500/30",
};

export default function HomePage() {
  const [questions, setQuestions] = useState<QuestionSummary[]>([]);
  const [topics, setTopics] = useState<TopicItem[]>([]);
  const [search, setSearch] = useState("");
  const [difficulty, setDifficulty] = useState<Difficulty | "">("");
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchTopics().then(setTopics).catch(() => {});
  }, []);

  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      setLoading(true);
      setError(null);
      fetchQuestions({ difficulty, topic, q: search })
        .then((data) => {
          if (active) setQuestions(data);
        })
        .catch((err: unknown) => {
          if (active) {
            setError(err instanceof Error ? err.message : "Failed to load questions");
          }
        })
        .finally(() => {
          if (active) setLoading(false);
        });
    }, 150);

    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [search, difficulty, topic]);

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <header className="mb-8 flex flex-wrap items-end justify-between gap-4 border-b border-neutral-800 pb-6">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-neutral-100">
            CodeBench
          </h1>
          <p className="mt-1 text-sm text-neutral-400">
            Phase 1 problem catalogue — select a problem to open the coding workspace.
          </p>
        </div>
        <span className="text-xs text-neutral-500">
          {questions.length} problem{questions.length === 1 ? "" : "s"}
        </span>
      </header>

      <section className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-3">
        <input
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search by title or slug..."
          className="rounded-lg border border-neutral-800 bg-neutral-900 px-3 py-2 text-sm text-neutral-100 placeholder:text-neutral-500 focus:border-neutral-600 focus:outline-none"
        />
        <select
          aria-label="Difficulty filter"
          value={difficulty}
          onChange={(e) => setDifficulty(e.target.value as Difficulty | "")}
          className="rounded-lg border border-neutral-800 bg-neutral-900 px-3 py-2 text-sm text-neutral-100 focus:border-neutral-600 focus:outline-none"
        >
          <option value="">All difficulties</option>
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>
        <select
          aria-label="Topic filter"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          className="rounded-lg border border-neutral-800 bg-neutral-900 px-3 py-2 text-sm text-neutral-100 focus:border-neutral-600 focus:outline-none"
        >
          <option value="">All topics</option>
          {topics.map((t) => (
            <option key={t.slug} value={t.slug}>
              {t.name}
            </option>
          ))}
        </select>
      </section>

      {error && (
        <div className="rounded-lg border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-300">
          {error}
        </div>
      )}

      {!error && loading && (
        <div className="py-12 text-center text-sm text-neutral-400">Loading questions...</div>
      )}

      {!error && !loading && questions.length === 0 && (
        <div className="rounded-lg border border-neutral-800 bg-neutral-900/50 py-12 text-center text-sm text-neutral-400">
          No matching questions found.
        </div>
      )}

      {!error && !loading && questions.length > 0 && (
        <div className="overflow-hidden rounded-xl border border-neutral-800 bg-neutral-900/40">
          <ul className="divide-y divide-neutral-800">
            {questions.map((item) => (
              <li key={item.id}>
                <Link
                  href={`/questions/${item.slug}`}
                  className="flex flex-wrap items-center justify-between gap-4 px-5 py-4 transition hover:bg-neutral-900"
                >
                  <div className="min-w-0">
                    <p className="font-medium text-neutral-100">{item.title}</p>
                    <p className="mt-0.5 text-xs text-neutral-500">{item.slug}</p>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    {item.topics.map((t) => (
                      <span
                        key={t}
                        className="rounded-md border border-neutral-800 bg-neutral-950 px-2 py-0.5 text-xs text-neutral-400"
                      >
                        {t}
                      </span>
                    ))}
                    <span
                      className={`rounded-md border px-2.5 py-0.5 text-xs font-medium capitalize ${DIFFICULTY_STYLES[item.difficulty]}`}
                    >
                      {item.difficulty}
                    </span>
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}
    </main>
  );
}
