"""LangGraph interview state machine managing Phase 3 turn transitions."""

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from app.interview.llm_client import GroqClient
from app.interview.prompts import (
    MAX_CODE_CHARS,
    MAX_RECENT_TURNS,
    build_opening_messages,
    build_turn_messages,
    compact_text,
    parse_turn_output,
)
from app.interview.redaction import (
    SafeLLMContext,
    SafeQuestionContext,
    SafeTurn,
    build_safe_llm_context,
)

Tier = Literal["fast", "reasoning"]
_FAST_PHASES = frozenset({"clarify", "approach", "code"})


class InterviewGraphState(TypedDict):
    """State passed through the LangGraph StateGraph for one interview turn."""

    phase: str
    hint_level: int
    language: str
    candidate_code: str
    latest_verdict: str | None
    summary: str
    question: SafeQuestionContext
    turns: list[SafeTurn]
    blocked_literals: list[str]
    safe_ctx: SafeLLMContext | None
    reply: str
    next_phase: str
    hint_delta: int
    clarification_note: str | None
    model_used: str


def select_tier(phase: str) -> Tier:
    """Route clarify/approach/code to fast tier and complexity/twist to reasoning tier."""
    return "fast" if phase in _FAST_PHASES else "reasoning"


def build_interview_graph(client: GroqClient):
    """Compile a LangGraph StateGraph bound to an injectable GroqClient."""

    def prepare_context(state: InterviewGraphState) -> dict[str, object]:
        bounded_code = compact_text(state["candidate_code"], MAX_CODE_CHARS)
        recent_turns = state["turns"][-MAX_RECENT_TURNS:]
        safe_ctx = build_safe_llm_context(
            question=state["question"],
            language=state["language"],
            candidate_code=bounded_code,
            turns=recent_turns,
            blocked_literals=state["blocked_literals"],
        )
        return {"safe_ctx": safe_ctx}

    def route_tier(state: InterviewGraphState) -> str:
        return "fast_turn" if select_tier(state["phase"]) == "fast" else "reasoning_turn"

    async def _invoke_tier(state: InterviewGraphState, tier: Tier) -> dict[str, object]:
        safe_ctx = state["safe_ctx"]
        assert safe_ctx is not None
        messages = build_turn_messages(
            safe_ctx,
            phase=state["phase"],
            hint_level=state["hint_level"],
            summary=state["summary"],
            latest_verdict=state["latest_verdict"],
        )
        resp = await client.chat(messages, tier=tier, max_tokens=400)
        parsed = parse_turn_output(resp.content, state["phase"])
        return {
            "reply": parsed.reply,
            "next_phase": parsed.next_phase,
            "hint_delta": parsed.hint_delta,
            "clarification_note": parsed.clarification_note,
            "model_used": resp.model_used,
        }

    async def fast_turn(state: InterviewGraphState) -> dict[str, object]:
        return await _invoke_tier(state, "fast")

    async def reasoning_turn(state: InterviewGraphState) -> dict[str, object]:
        return await _invoke_tier(state, "reasoning")

    builder = StateGraph(InterviewGraphState)
    builder.add_node("prepare_context", prepare_context)
    builder.add_node("fast_turn", fast_turn)
    builder.add_node("reasoning_turn", reasoning_turn)
    builder.add_edge(START, "prepare_context")
    builder.add_conditional_edges(
        "prepare_context",
        route_tier,
        {"fast_turn": "fast_turn", "reasoning_turn": "reasoning_turn"},
    )
    builder.add_edge("fast_turn", END)
    builder.add_edge("reasoning_turn", END)
    return builder.compile()


async def generate_opening_turn(
    client: GroqClient,
    *,
    question: SafeQuestionContext,
    company_slug: str,
    role_slug: str,
    ambiguity_level: str,
    blocked_literals: list[str] | None = None,
) -> tuple[str, str]:
    """Generate the opening story-framed interviewer turn through the redaction boundary."""
    safe_ctx = build_safe_llm_context(
        question=question,
        language="python",
        candidate_code="",
        turns=[],
        blocked_literals=blocked_literals or [],
    )
    messages = build_opening_messages(
        safe_ctx,
        company_slug=company_slug,
        role_slug=role_slug,
        ambiguity_level=ambiguity_level,
    )
    resp = await client.chat(messages, tier="fast", max_tokens=350)
    parsed = parse_turn_output(resp.content, "clarify")
    return parsed.reply, resp.model_used


async def run_interview_turn(
    client: GroqClient,
    *,
    phase: str,
    hint_level: int,
    language: str,
    candidate_code: str,
    latest_verdict: str | None,
    summary: str,
    question: SafeQuestionContext,
    turns: list[SafeTurn],
    blocked_literals: list[str] | None = None,
) -> InterviewGraphState:
    """Execute one step of the LangGraph interview state machine."""
    graph = build_interview_graph(client)
    initial: InterviewGraphState = {
        "phase": phase,
        "hint_level": hint_level,
        "language": language,
        "candidate_code": candidate_code,
        "latest_verdict": latest_verdict,
        "summary": summary,
        "question": question,
        "turns": turns,
        "blocked_literals": blocked_literals or [],
        "safe_ctx": None,
        "reply": "",
        "next_phase": phase,
        "hint_delta": 0,
        "clarification_note": None,
        "model_used": "",
    }
    return await graph.ainvoke(initial)

