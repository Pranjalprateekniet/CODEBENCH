import type { QuestionDetail } from "@/lib/api";

export function ProblemPane({ question }: { question: QuestionDetail }) {
  return (
    <div className="h-full overflow-y-auto p-6">
      <div className="mb-5 flex flex-wrap gap-2">
        {question.topics.map((topic) => (
          <span
            key={topic}
            className="rounded-md border border-neutral-800 bg-neutral-900 px-2 py-0.5 text-xs text-neutral-400"
          >
            {topic}
          </span>
        ))}
      </div>

      <section className="space-y-3">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-neutral-400">
          Problem Statement
        </h2>
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-neutral-200">
          {question.statement_md}
        </p>
      </section>

      <section className="mt-6 space-y-3">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-neutral-400">
          Examples
        </h2>
        <div className="space-y-3">
          {question.examples.map((ex, idx) => (
            <div
              key={idx}
              className="rounded-lg border border-neutral-800 bg-neutral-900/70 p-3.5 text-xs"
            >
              <p className="font-mono text-neutral-200">
                <span className="text-neutral-500">Input: </span>
                {ex.input}
              </p>
              <p className="mt-1 font-mono text-neutral-200">
                <span className="text-neutral-500">Output: </span>
                {ex.output}
              </p>
              {ex.explanation && (
                <p className="mt-1.5 text-neutral-400">
                  <span className="text-neutral-500">Explanation: </span>
                  {ex.explanation}
                </p>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="mt-6 space-y-2">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-neutral-400">
          Constraints
        </h2>
        <pre className="whitespace-pre-wrap rounded-lg border border-neutral-800 bg-neutral-900/50 p-3.5 font-mono text-xs leading-relaxed text-neutral-300">
          {question.constraints_md}
        </pre>
      </section>
    </div>
  );
}

