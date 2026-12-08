<div align="center">

# 🛡️ Sentinel Skills

**Security-First, Self-Improving AI Coding Skills for Every Model & Agent.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/Skills-8%20Ready-2563EB.svg)](#skill-catalog)
[![Multi-Language SAST](https://img.shields.io/badge/Security%20Scan-Python%20%7C%20Java%20%7C%20.NET%20%7C%20React%20%7C%20TS%20%7C%20Go%20%7C%20Node-DC2626.svg)](#pre-change-security-scanning)
[![Works With](https://img.shields.io/badge/Works%20With-Antigravity%20%7C%20Claude%20%7C%20ChatGPT%20%7C%20OpenCode%20%7C%20Cursor-7C3AED.svg)](#cross-agent-setup)

*Give any AI coding assistant—frontier, lightweight, or free—pre-change multi-language security scanning, a Project Knowledge Graph, continuous mistake memory, and automated code review.*

[Quick Install](#quick-install) · [Skill Catalog](#skill-catalog) · [Security Scanning](#pre-change-security-scanning) · [Cross-Agent Setup](#cross-agent-setup)

</div>

---

## Why Sentinel Skills?

AI coding assistants often skip security checks, waste tokens reading files one by one, and repeat the same bugs across sessions. **`sentinel-skills`** fixes all three with zero-dependency Python tooling (stdlib only) and 8 modular `SKILL.md` playbooks:

- **Pre-change & pre-commit security gate**: Scans **Python, Java/Kotlin, .NET/C#, React, TypeScript, Node, and Go** for secrets, injection, XSS, weak crypto, TLS bypasses, and outdated/vulnerable dependencies before code is edited or committed.
- **Jump straight to the exact line**: `.agent/KNOWLEDGE_GRAPH.md` indexes files, exported symbols, line numbers, and `imported_by` blast radius.
- **Never repeat a mistake**: `self-improve` records root-cause fixes into `lessons.md` so even smaller or free models learn from every past session.

---

## Quick Install

```bash
git clone https://github.com/amanawsm/sentinel-skills.git
cd sentinel-skills
chmod +x install.sh

# Install globally across Antigravity, Claude Code, Codex, and OpenCode:
./install.sh all

# Connect any new or existing project to the centralized Knowledge Graph, Lessons & Security Gate:
python3 scripts/init_project.py /path/to/your/project
```

Or target a single environment:

```bash
./install.sh antigravity   # -> ~/.gemini/config/skills
./install.sh claude        # -> ~/.claude/skills
./install.sh codex         # -> ~/.codex/skills
./install.sh opencode      # -> ~/.config/opencode/skills
./install.sh project       # -> ./.agent/skills (repo-local)
```

---

## Skill Catalog

| Skill | What It Does | Best For |
| :--- | :--- | :--- |
| 🛡️ **[`security-guard`](skills/security-guard/SKILL.md)** | Multi-language SAST + secret scanner + dependency/stable-version audit + blast-radius check before edits & commits. | Python, Java, .NET, React, TS, Go, Node |
| 🧠 **[`knowledge-graph`](skills/knowledge-graph/SKILL.md)** | Generates `.agent/KNOWLEDGE_GRAPH.md` & `knowledge-graph.json` with symbols, line numbers, and `imported_by` edges. | Fast navigation & smaller/free models |
| 📈 **[`self-improve`](skills/self-improve/SKILL.md)** | Reads global + project `lessons.md` before edits and appends deduplicated root-cause fixes after bugs. | Continuous learning across sessions & agents |
| 🔍 **[`code-reviewer`](skills/code-reviewer/SKILL.md)** | Reviews `git diff` using `security-guard`, Knowledge Graph (`imported_by`), past lessons, and test/lint checks. | Pre-commit quality gates & regression prevention |
| 🏛️ **[`plan-council`](skills/plan-council/SKILL.md)** | Runs a 3-lens pre-code review (Architect, Edge-Case, Security/Performance) before implementation. | Complex features & architectural refactors |
| ⏱️ **[`quota-saver`](skills/quota-saver/SKILL.md)** | Routes lookups/simple edits to `flash` / `flash_lite` subagents, slices reads, and prompts `/compact`. | Long threads, rate limits & saving quota |
| 🎨 **[`animated-web`](skills/animated-web/SKILL.md)** | Guides 60fps CSS/JS animated promo pages, `IntersectionObserver` reveals, interactive mockups & SEO. | Product landing pages & static sites |
| 🔐 **[`github-security`](skills/github-security/SKILL.md)** | Audits `.gitignore`, secrets, tokens, and signed GitHub Releases (`gh release`). | Safe commits, keystores & public repos |

---

## Pre-Change Security Scanning

Run `security_scan.py` before modifying sensitive files or committing:

```bash
python3 skills/security-guard/scripts/security_scan.py \
  --path /path/to/project \
  --target src/db/client.ts \
  --audit
```

- Exits with code `1` if any **`CRITICAL`** or **`HIGH`** issue is detected (hardcoded keys, SQL/command injection, `eval`, `BinaryFormatter`, `InsecureSkipVerify`, `TrustAllCerts`, `dangerouslySetInnerHTML`, etc.).
- Automatically checks dependency vulnerabilities and outdated versions (`npm audit`, `pip list --outdated`, `dotnet list package --vulnerable`, `go.mod`).
- Prints all impacted callers (`imported_by`) from `.agent/knowledge-graph.json`.

---

## Cross-Agent Setup

| Platform / Agent | How to Use |
| :--- | :--- |
| **Antigravity** | Run `./install.sh antigravity` — skills auto-load from `~/.gemini/config/skills/`. |
| **Claude Code** | Run `./install.sh claude` — skills load from `~/.claude/skills/`. |
| **ChatGPT / OpenRouter** | Paste the target `SKILL.md` (and `.agent/KNOWLEDGE_GRAPH.md`) into your system/project instructions. |
| **Codex / Cursor / OpenCode** | Add an `AGENTS.md` at your repo root telling the agent to run `security_scan.py` and read `.agent/KNOWLEDGE_GRAPH.md` + `.agent/lessons.md`. |

---

## How Sentinel Skills Grows

```text
  Task Starts ──▶ Read .agent/KNOWLEDGE_GRAPH.md + lessons.md
                        │
                        ▼
           Plan (plan-council) ──▶ Pre-Change Scan (security-guard)
                        │
                        ▼
           Implement (quota-saver) ──▶ Review & Gate (code-reviewer)
                        │
                        ▼
           New fix? ──▶ log_lesson.py + build_kg.py ──▶ Smarter Next Run
```

---

## License

MIT
