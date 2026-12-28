---
name: loc-audit
description: Audits touched files in apps/ against the 250-line per-file limit and flags unnecessary boilerplate. Use before committing a task.
---

# LOC & Simplicity Audit

Check all modified or newly created files inside `apps/`:
1. Count non-blank, non-comment lines per file. Flag any file over 250 lines or function over 40 lines.
2. Flag premature abstractions (unused interfaces, unnecessary Repository/Factory/DTO layers).
3. Suggest concrete ways to flatten redundant files while keeping security boundaries intact.
4. Remind me to update `docs/FILE_MAP.md` if any file was added or removed.
