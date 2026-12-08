---
name: self-improve
description: >-
  Continuous self-improvement skill for any model (free, small, or frontier) and
  any agent (Antigravity, Claude, ChatGPT, OpenRouter, or terminal). Reads past
  mistakes from ~/.gemini/config/skills/self-improve/references/lessons.md and
  .agent/lessons.md before working, and logs new root-cause fixes so errors are
  never repeated.
---

# Continuous Self-Improvement (Cross-Agent Memory)

## 1. Before Starting Any Non-Trivial Task
1. Read `~/.gemini/config/skills/self-improve/references/lessons.md` (global cross-project rules).
2. Read `<workspace>/.agent/lessons.md` (project-specific rules).
3. Apply those constraints up front so even a lightweight/free model avoids known traps.

## 2. Whenever You Hit & Fix a Bug, Build Error, or User Correction
Immediately record a concise, actionable rule (`Problem -> Root Cause -> Fix`) so future sessions never repeat it:

```bash
python3 ~/.gemini/config/skills/self-improve/scripts/log_lesson.py \
  --scope both \
  --project "<project_root>" \
  --category "Android|React|DB|UI|Build" \
  --title "Short unique title" \
  --rule "Exact root cause and verified fix."
```

## 3. Rules for High-Signal Lessons
- Keep each lesson to **1–2 sentences** with exact file/symbol/flag names.
- Never log vague advice ("be careful"); log concrete checks ("Add `-dontwarn com.gemalto.jp2.**` in `proguard-rules.pro` when building R8 with `pdfbox-android`").
- Use `--scope global` for platform-wide rules (Gradle, React Compiler, ADB) and `--scope project` for repo-specific rules.
