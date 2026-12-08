---
name: knowledge-graph
description: >-
  Generate and query a lightweight, cross-agent Project Knowledge Graph
  (.agent/KNOWLEDGE_GRAPH.md and .agent/knowledge-graph.json) so any model
  (including small/free models on Antigravity, Claude, ChatGPT, or OpenRouter)
  can jump straight to exact files, symbols, line numbers, and dependency edges
  without reading files one by one.
---

# Project Knowledge Graph

## When to Use
- At the start of a task in any project: read `.agent/KNOWLEDGE_GRAPH.md` first instead of running broad directory scans.
- Whenever files are added, renamed, or refactored: regenerate the graph so the index stays fresh.
- Before editing a shared service, DB repository, or component: check `imported_by` in `.agent/knowledge-graph.json` to see all callers.

## Workflow

1. **Read the existing graph first** (1 tool call):
   - Read `<workspace>/.agent/KNOWLEDGE_GRAPH.md`.
   - Jump directly to the listed `file` and `L<line>` for the symbols you need.
2. **Generate or refresh the graph**:
   ```bash
   python3 ~/.gemini/config/skills/knowledge-graph/scripts/build_kg.py "<project_root>"
   ```
3. **Check blast radius before editing**:
   - Inspect `imported_by` for the target file in `<workspace>/.agent/knowledge-graph.json`.
   - Verify or update affected callers after making changes.
