---
name: quota-saver
description: >-
  Conserve Antigravity quota and keep long threads fast by routing simple lookups
  and edits to lighter models (flash / flash_lite subagents), reading code economically,
  and prompting /compact when context grows large. Activate when the user asks to save
  quota, use lighter models, speed up long threads, or work within rate limits.
---

# Quota Saver & Lighter-Model Routing

Use this workflow to minimize main-model token/quota usage and keep long conversations fast.

## 1. Route Simple Work to Lighter Subagent Models

Even when the main chat model is fixed to a frontier model (e.g., Gemini 4 Hydrogen), `invoke_subagent` supports lighter models via its `Model` parameter:

- **`Model: "flash_lite"`**: Use for trivial, mechanical, or high-volume tasks:
  - Searching files, listing directories, or extracting specific symbol names/line numbers.
  - Summarizing long command/build logs before bringing results into the main thread.
- **`Model: "flash"`**: Use for simple, well-scoped tasks:
  - Small single-file edits, formatting, doc updates, or targeted codebase Q&A.
  - Running checks (`typecheck`, `lint`, `test`) and returning only failing lines.
- **Main model (`inherit`)**: Reserve for architecture decisions, multi-file refactors, and final verification.

## 2. Keep Context Small on Long Threads

1. **Locate before reading**: Always run `grep` / `rg -n` first; never read entire large files when only one function is needed.
2. **Slice reads**: Pass `StartLine` and `EndLine` (<= 150 lines) to `read_file`. Never re-read unchanged lines.
3. **Batch tool calls**: Combine independent reads/searches into a single turn to avoid extra round-trips.
4. **Recommend `/compact`**: When a conversation has many turns or large build outputs, suggest the user run `/compact` to summarize history and free context.

## 3. Optional Free Gemini API Key Fallback

If Antigravity quota is exhausted and the user has a free Google AI Studio `GEMINI_API_KEY`, use the installed `gemini-api-cli` skill (`gemini-api` CLI) for standalone text, media, or research tasks outside the main model quota.
