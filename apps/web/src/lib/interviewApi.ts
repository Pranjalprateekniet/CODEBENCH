import type { Difficulty, LanguageId } from "@/lib/api";

export type InterviewPhase =
  | "clarify"
  | "approach"
  | "code"
  | "complexity"
  | "twist"
  | "completed";

export type InterviewStatus = "active" | "completed" | "abandoned";

export interface ProfileMatchInfo {
  confidence_score?: number;
  source_provenance?: string;
  ambiguity_level?: string;
  is_fallback?: boolean;
}

export interface InterviewTurn {
  turn_index: number;
  speaker: "interviewer" | "candidate" | "system" | string;
  phase: string;
  content: string;
  model_used?: string | null;
  created_at: string;
}

export interface InterviewSession {
  id: number;
  question_slug: string;
  question_title: string;
  company_slug: string;
  role_slug: string;
  difficulty: Difficulty;
  target_topic: string | null;
  phase: InterviewPhase;
  status: InterviewStatus;
  hint_level: number;
  match_reason: string;
  profile_match: ProfileMatchInfo;
  turns: InterviewTurn[];
}

export interface CreateInterviewPayload {
  company_slug: string;
  role_slug: string;
  difficulty: Difficulty;
  target_topic?: string | null;
  question_slug?: string | null;
}

export interface PostTurnPayload {
  message: string;
  language: LanguageId;
  candidate_code: string;
  latest_verdict?: string | null;
}

export interface PostTurnResponse {
  interview_id: number;
  phase: InterviewPhase;
  status: InterviewStatus;
  hint_level: number;
  candidate_turn: InterviewTurn;
  interviewer_turn: InterviewTurn;
}

export class InterviewApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

function mapErrorMessage(status: number, detail: string): string {
  if (status === 429) {
    return "Rate limit or Groq quota reached. Please wait a moment and try again.";
  }
  if (status === 409) {
    return "This interview session is already completed.";
  }
  if (status === 503) {
    return "AI interviewer is temporarily unavailable. Please try again shortly.";
  }
  if (status === 404) {
    return "Interview session was not found.";
  }
  return detail || `Request failed (${status})`;
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    cache: "no-store",
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const detail =
      body && typeof body.detail === "string" ? body.detail : res.statusText;
    throw new InterviewApiError(res.status, mapErrorMessage(res.status, detail));
  }
  return (await res.json()) as T;
}

export function createInterview(
  payload: CreateInterviewPayload,
): Promise<InterviewSession> {
  return requestJson<InterviewSession>("/api/interviews", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getInterview(interviewId: number): Promise<InterviewSession> {
  return requestJson<InterviewSession>(`/api/interviews/${interviewId}`);
}

export function sendInterviewTurn(
  interviewId: number,
  payload: PostTurnPayload,
): Promise<PostTurnResponse> {
  return requestJson<PostTurnResponse>(`/api/interviews/${interviewId}/turns`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

