---
name: plan-council
description: >-
  Run a structured multi-perspective plan review before writing code. Evaluates
  architecture, edge cases, security, performance, and UX trade-offs—using parallel
  subagents in Antigravity or structured critic roles in Claude, ChatGPT, or OpenCode.
---

# Plan Council (Multi-Perspective Plan Discussion)

Use this skill before major features, refactors, or architectural changes so flaws are caught *before* coding.

## 1. Present the Proposed Plan
Summarize in 4–6 bullet points:
- Goal & user-visible behavior
- Files/modules to create or modify (using `.agent/KNOWLEDGE_GRAPH.md`)
- Data/schema changes and migrations

## 2. Run 3 Critic Lenses (Parallel Subagents or Self-Review)
If subagents are available (e.g., Antigravity `invoke_subagent` with `Model: "flash"`), run these in parallel; otherwise evaluate each lens sequentially:
1. **Architect & Simplicity Lens**: Are we duplicating logic or over-engineering? Can we reuse existing helpers?
2. **Edge-Case & Reliability Lens**: What happens offline, on cold start, with empty/null data, or on permission denial?
3. **Security & Performance Lens**: Are secrets/tokens protected? Are there N+1 queries, memory leaks, or heavy main-thread work?

## 3. Synthesize & Align
- List any concrete risks found and how the plan mitigates them.
- Highlight key trade-offs or open questions for the user to approve before implementation begins.
- After execution, log any newly discovered pitfall via `self-improve`.
