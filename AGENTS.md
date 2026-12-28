# CodeBench Project Rules

## Scope & Phase Discipline
- Read @docs/planner.md and the assigned Task ID before planning or coding. Execute ONE task ID only.
- Stay strictly inside the current phase. Do not add AI, voice, or story code before their phase gates.
- Never add a new dependency, service, or Docker container without explicit human approval.

## Codebase Size & Simplicity (< 10,000 LOC Target)
- Soft cap: 200 lines per file; hard cap: 250 lines per file. Functions should stay under 40 lines.
- Prefer flat, readable code over premature abstractions. Do NOT create Repository/Factory/BaseClass layers unless explicitly requested.
- Before creating a new file, explain why the logic cannot live in an existing module.
- Update @docs/FILE_MAP.md with a 1-line summary whenever you create or delete a file.

## Security & Architecture Boundaries
- Candidate code NEVER executes inside the FastAPI process.
- Private test cases NEVER appear in API responses, logs, or LLM context.
- Schema changes happen ONLY via Alembic migrations.
- Never commit secrets.

## Verification & Comprehension
- Every task ships with tests. Never edit, weaken, or skip a test to make it pass.
- After finishing a task, output a concise "File-by-File Walkthrough" covering: (1) what changed, (2) data flow, and (3) any edge cases.