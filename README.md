<div align="center">

# ⚡ Agent Skills

**Portable, zero-dependency AI agent skills that work everywhere.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/Skills-7%20Ready-2563EB.svg)](#skill-catalog)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Stdlib%20Only)-059669.svg)](#quick-install)
[![Works With](https://img.shields.io/badge/Works%20With-Antigravity%20%7C%20Claude%20%7C%20ChatGPT%20%7C%20OpenCode%20%7C%20Cursor-7C3AED.svg)](#cross-agent-setup)

*Give any AI coding model—frontier, lightweight, or free—a Project Knowledge Graph, continuous mistake memory, structured plan reviews, and automated code review.*

[Quick Install](#quick-install) · [Skill Catalog](#skill-catalog) · [Cross-Agent Setup](#cross-agent-setup) · [How It Grows](#how-the-knowledge-base-grows)

</div>

---

## Why Agent Skills?

Most coding assistants waste tokens re-reading files one by one and repeat the same build or framework mistakes across sessions. **`agent-skills`** solves both with two tiny Python helpers (pure stdlib, no `pip install`) and 7 modular `SKILL.md` playbooks:

- **Jump directly to the right line**: `.agent/KNOWLEDGE_GRAPH.md` maps files, exported symbols, line numbers, and `imported_by` edges.
- **Never repeat a mistake**: `self-improve` logs root-cause fixes into `lessons.md` so even smaller or free models avoid known traps.
- **Works across every tool**: Drop into **Antigravity**, **Claude Code**, **ChatGPT / Codex**, **OpenCode**, **Cursor**, **OpenRouter**, or any terminal workflow.

---

## Quick Install

```bash
git clone https://github.com/amanawsm/agent-skills.git
cd agent-skills
chmod +x install.sh

# Install globally across Antigravity, Claude Code, Codex, and OpenCode:
./install.sh all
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
| 🧠 **[`knowledge-graph`](skills/knowledge-graph/SKILL.md)** | Generates `.agent/KNOWLEDGE_GRAPH.md` & `knowledge-graph.json` with symbols, line numbers, and `imported_by` edges. | Fast navigation, blast-radius checks, smaller/free models |
| 📈 **[`self-improve`](skills/self-improve/SKILL.md)** | Reads global + project `lessons.md` before edits and appends deduplicated root-cause fixes after bugs. | Continuous learning across sessions & agents |
| 🔍 **[`code-reviewer`](skills/code-reviewer/SKILL.md)** | Reviews `git diff` using the Knowledge Graph (`imported_by`), past lessons, and test/lint verification. | Pre-commit quality gates & regression prevention |
| 🏛️ **[`plan-council`](skills/plan-council/SKILL.md)** | Runs a 3-lens pre-code review (Architect, Edge-Case, Security/Performance) before implementation. | Complex features, refactors & architectural decisions |
| ⏱️ **[`quota-saver`](skills/quota-saver/SKILL.md)** | Routes lookups/simple edits to `flash` / `flash_lite` subagents, slices reads, and prompts `/compact`. | Long threads, rate limits & conserving model quota |
| 🎨 **[`animated-web`](skills/animated-web/SKILL.md)** | Guides 60fps CSS/JS animated promo pages, `IntersectionObserver` reveals, interactive mockups & SEO. | Product landing pages, portfolios & static sites |
| 🔐 **[`github-security`](skills/github-security/SKILL.md)** | Audits `.gitignore`, secrets, dependencies, tokens, and signed GitHub Releases (`gh release`). | Safe commits, mobile keystores & public repositories |

<details>
<summary><strong>Preview: Knowledge Graph &amp; Self-Improve Commands</strong></summary>

```bash
# 1. Index any TypeScript, JS, Kotlin, Java, Python, or HTML repository:
python3 skills/knowledge-graph/scripts/build_kg.py /path/to/project

# 2. Log a newly discovered bug or build fix (global + project):
python3 skills/self-improve/scripts/log_lesson.py \
  --scope both \
  --project /path/to/project \
  --category "Android/Build" \
  --title "R8 missing JP2 warning with pdfbox-android" \
  --rule "Add -dontwarn com.gemalto.jp2.** to android/app/proguard-rules.pro."
```

</details>

---

## Cross-Agent Setup

| Platform / Agent | How to Use |
| :--- | :--- |
| **Antigravity** | Run `./install.sh antigravity` — skills are auto-discovered in `~/.gemini/config/skills/`. |
| **Claude Code** | Run `./install.sh claude` — skills load from `~/.claude/skills/`. |
| **ChatGPT / OpenRouter** | Paste the target `SKILL.md` (and `.agent/KNOWLEDGE_GRAPH.md`) into your system/project instructions. |
| **Codex / Cursor / OpenCode** | Add an `AGENTS.md` at your repo root telling the agent to read `.agent/KNOWLEDGE_GRAPH.md` and `.agent/lessons.md` first. |

<details>
<summary><strong>Sample <code>AGENTS.md</code> for Any Repository</strong></summary>

```markdown
# Agent Instructions

1. Read `.agent/KNOWLEDGE_GRAPH.md` first to jump straight to exact files and line numbers.
2. Read `.agent/lessons.md` before editing so past mistakes are never repeated.
3. Run your project's typecheck/lint/test suite after edits.
4. Log new fixes with `log_lesson.py` and refresh `.agent/KNOWLEDGE_GRAPH.md` with `build_kg.py`.
```

</details>

---

## How the Knowledge Base Grows

```text
  Task Starts ──▶ Read .agent/KNOWLEDGE_GRAPH.md + lessons.md
                        │
                        ▼
                 Plan (plan-council) ──▶ Implement (quota-saver)
                        │
                        ▼
                 Verify & Review (code-reviewer + github-security)
                        │
                        ▼
           New fix? ──▶ log_lesson.py + build_kg.py ──▶ Smarter Next Run
```

---

## Contributing & License

Pull requests for new `SKILL.md` playbooks, language parsers in `build_kg.py`, and installer targets are welcome!
Released under the [MIT License](LICENSE).
