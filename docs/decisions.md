# CodeBench — Phase 1 Open Decisions (Task P1-01)

Recorded: 2026-12-28

| ID | Decision | Final Choice | Notes / Implications |
| :--- | :--- | :--- | :--- |
| **OD-1** | Backend stack | **FastAPI (Python)** | Aligns with LangGraph and LiveKit Agents Python SDKs; avoids cross-service overhead of a separate Spring Boot core. |
| **OD-2** | Team weekly hours | **No fixed weekly-hour assumption** | Progress is tracked by milestone/task completion rather than assuming a fixed 15 h/week per person. |
| **OD-3** | Accounts in Phase 1 | **Lightweight dev-only auth (seeded dev user / simple session cookie gated by `APP_ENV=dev`); defer GitHub/Google OAuth until after all phases are complete** | Keep the `users` table OAuth-ready in `P1-03` for later integration, while avoiding external OAuth setup during Phases 1–5. |
| **OD-4** | Question source | **10 original questions** | Covers arrays, hashing, two pointers, stack, trees, graphs, and DP. Public repositories used for metadata only (title, link, company, frequency); all statements and tests written originally. |
| **OD-5** | Where Judge0 runs | **Dedicated Ubuntu 22.04 VM** | Pinned Judge0 CE >= 1.13.1, isolated from the API host (not run on Windows, WSL2, or macOS). |

