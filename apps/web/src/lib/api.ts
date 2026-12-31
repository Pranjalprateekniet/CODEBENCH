export type LanguageId = "java" | "python" | "cpp";
export type Difficulty = "easy" | "medium" | "hard";

export interface TopicItem {
  slug: string;
  name: string;
}

export interface QuestionSummary {
  id: number;
  slug: string;
  title: string;
  difficulty: Difficulty;
  topics: string[];
}

export interface QuestionExample {
  input: string;
  output: string;
  explanation?: string | null;
}

export interface QuestionDetail extends QuestionSummary {
  statement_md: string;
  constraints_md: string;
  examples: QuestionExample[];
  starter_code: Record<LanguageId, string>;
  signature: Record<string, unknown>;
  limits: Record<string, unknown>;
}

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`API ${res.status}: ${res.statusText}`);
  }
  return (await res.json()) as T;
}

export function fetchQuestions(filters?: {
  difficulty?: Difficulty | "";
  topic?: string;
  q?: string;
}): Promise<QuestionSummary[]> {
  const params = new URLSearchParams();
  if (filters?.difficulty) params.set("difficulty", filters.difficulty);
  if (filters?.topic) params.set("topic", filters.topic);
  if (filters?.q?.trim()) params.set("q", filters.q.trim());
  const qs = params.toString();
  return getJson<QuestionSummary[]>(`/api/questions${qs ? `?${qs}` : ""}`);
}

export function fetchQuestion(slug: string): Promise<QuestionDetail> {
  return getJson<QuestionDetail>(`/api/questions/${encodeURIComponent(slug)}`);
}

export function fetchTopics(): Promise<TopicItem[]> {
  return getJson<TopicItem[]>("/api/topics");
}

export async function fetchDrafts(slug: string): Promise<Partial<Record<LanguageId, string>>> {
  const data = await getJson<{ drafts: Partial<Record<LanguageId, string>> }>(
    `/api/questions/${encodeURIComponent(slug)}/drafts`,
  );
  return data.drafts;
}

export async function saveDraft(
  slug: string,
  language: LanguageId,
  code: string,
): Promise<{ language: LanguageId; code: string; updated_at: string }> {
  const res = await fetch(
    `${API_BASE}/api/questions/${encodeURIComponent(slug)}/drafts/${language}`,
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    },
  );
  if (!res.ok) throw new Error(`API ${res.status}: ${res.statusText}`);
  return (await res.json()) as { language: LanguageId; code: string; updated_at: string };
}

export type RunVerdict =
  | "Accepted" | "Wrong Answer" | "Compilation Error"
  | "Runtime Error" | "Time Limit Exceeded" | "Internal Error";

export interface ErrorMarker { line: number; message: string }

export interface CaseResult {
  ordinal: number; input: unknown; expected: unknown; actual: unknown;
  passed: boolean; stdout?: string | null; error?: string | null;
}

export interface RunResponse {
  verdict: RunVerdict; passed: number; total: number;
  time_ms?: number | null; memory_kb?: number | null; cases: CaseResult[];
  compile_error?: string | null; stderr?: string | null; stdout?: string | null;
  markers: ErrorMarker[];
}

export type SubmitVerdict = RunVerdict | "Memory Limit Exceeded";

export interface SubmitResponse {
  snapshot_id: number; verdict: SubmitVerdict; passed: number; total: number;
  time_ms?: number | null; memory_kb?: number | null;
  compile_error?: string | null; error_markers: ErrorMarker[];
}

export const runCode = (
  slug: string,
  language: LanguageId,
  sourceCode: string,
  onStatus?: (status: JobStatus) => void,
) => executeAndPoll<RunResponse>("/api/code/run", slug, language, sourceCode, onStatus);

export const submitCode = (
  slug: string,
  language: LanguageId,
  sourceCode: string,
  onStatus?: (status: JobStatus) => void,
) => executeAndPoll<SubmitResponse>("/api/code/submit", slug, language, sourceCode, onStatus);

export type JobStatus = "queued" | "running" | "completed" | "failed";
interface JobAcceptedResponse { job_id: string; status: JobStatus; mode: "run" | "submit" }
interface JobStatusResponse<T> {
  job_id: string; status: JobStatus; mode: "run" | "submit";
  result?: T | null; error?: string | null;
}

async function pollExecutionJob<T>(
  jobId: string,
  onStatus?: (status: JobStatus) => void,
): Promise<T> {
  for (let i = 0; i < 120; i += 1) {
    const job = await getJson<JobStatusResponse<T>>(`/api/code/jobs/${encodeURIComponent(jobId)}`);
    onStatus?.(job.status);
    if (job.status === "completed" && job.result) return job.result;
    if (job.status === "failed") throw new Error(job.error || "Execution failed");
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  throw new Error("Execution polling timed out");
}

async function executeAndPoll<T>(
  path: string,
  slug: string,
  language: LanguageId,
  sourceCode: string,
  onStatus?: (status: JobStatus) => void,
): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Idempotency-Key": crypto.randomUUID(),
    },
    body: JSON.stringify({ slug, language, source_code: sourceCode }),
  });
  if (!res.ok) {
    const errBody = await res.json().catch(() => null);
    const detail =
      errBody && typeof errBody.detail === "string" ? errBody.detail : res.statusText;
    throw new Error(`API ${res.status}: ${detail}`);
  }
  const accepted = (await res.json()) as JobAcceptedResponse;
  onStatus?.(accepted.status);
  return pollExecutionJob<T>(accepted.job_id, onStatus);
}

