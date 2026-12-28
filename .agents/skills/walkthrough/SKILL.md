---
name: walkthrough
description: Explains every file created or modified in the current task before merging. Use after finishing a task or before opening a PR.
---

# File-by-File Walkthrough

Inspect the current git diff and explain every created or modified file in plain English:
1. **Purpose:** What the file does in one sentence.
2. **Data flow:** What calls it and what it calls.
3. **Key logic:** Core functions without pasting the entire file.
4. **Risks/Edge cases:** Assumptions, failure modes, or security boundaries touched.
5. **2-Minute Pitch:** A 3-bullet summary to explain to teammates.
