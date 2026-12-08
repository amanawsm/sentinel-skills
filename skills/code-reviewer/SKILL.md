---
name: code-reviewer
description: >-
  Review code changes using the Project Knowledge Graph and learned lessons.
  Checks blast radius (imported_by), catches regressions against past mistakes,
  runs typecheck/lint/tests, and delegates diff inspection to a lighter flash
  subagent when available. Works in Antigravity, Claude, ChatGPT, and terminals.
---

# Code Reviewer & Verifier

## 1. Gather Diff & Impact Scope
1. Run `git diff --stat` and `git diff` on changed files.
2. Run the `security-guard` pre-commit scan (`security_scan.py --path "<project_root>" --audit`) to catch secrets, vulnerabilities, and affected callers.
3. Check `<workspace>/.agent/knowledge-graph.json` for `imported_by` on every modified module to verify all callers still match updated signatures and return types.
4. Read `<workspace>/.agent/lessons.md` and `~/.gemini/config/skills/self-improve/references/lessons.md` to ensure no known pitfall is reintroduced.

## 2. Review Checklist (Any Model or Subagent)
If running inside Antigravity, you may delegate the checklist to `invoke_subagent` with `TypeName: "research"`, `Model: "flash"`, `Role: "Diff Reviewer"`:
- **Correctness & Edge Cases**: Null/empty inputs, async error handling, cleanup on unmount/delete.
- **React / Expo Rules**: No synchronous `setState` inside `useEffect`, Reanimated shared values use `.set(...)`, state declared before hooks that reference it.
- **Security & Privacy**: No hardcoded secrets, tokens stored in `expo-secure-store`, Scoped Storage (`MediaStore`) for Android gallery writes.
- **Duplication**: Shared helpers extracted instead of copy-pasted blocks.

## 3. Verify & Learn
1. Run the project's check suite (e.g. `npm run check` or `tsc --noEmit && npm test`).
2. If the review uncovered a new recurring bug or build issue, log it immediately with:
   ```bash
   python3 ~/.gemini/config/skills/self-improve/scripts/log_lesson.py \
     --scope both --project "<project_root>" --category "<Category>" \
     --title "<Short Title>" --rule "<Root cause and fix>"
   ```
3. Refresh the Knowledge Graph if files/exports changed:
   ```bash
   python3 ~/.gemini/config/skills/knowledge-graph/scripts/build_kg.py "<project_root>"
   ```
