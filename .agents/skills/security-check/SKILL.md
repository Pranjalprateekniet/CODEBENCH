---
name: security-check
description: Audits changes against CodeBench security boundaries (no candidate code in API, no private tests in logs/LLM context, no secrets).
---

# Security Boundary Check

Inspect the current git diff and verify:
1. **Execution isolation:** Candidate code never executes inside the FastAPI process.
2. **Private test secrecy:** Private test cases never appear in API responses, logs, stdout/stderr echoes, or LLM context.
3. **Schema & auth:** DB changes use Alembic migrations only; endpoints verify session/ownership.
4. **Secrets:** No API keys, passwords, or tokens are hardcoded or committed.
