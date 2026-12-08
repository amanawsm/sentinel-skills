# Agent Skills (`amanawsm/agent-skills`)

Portable, zero-dependency skills that work across **Antigravity**, **Claude Code**, **ChatGPT / Codex**, **OpenCode**, **Cursor**, **OpenRouter**, and any terminal agent—designed to help **any model** (frontier, lighter, or free) ship cleaner code and learn from past mistakes.

## Included Skills

| Skill | Purpose |
| :--- | :--- |
| **`knowledge-graph`** | Zero-dependency Python indexer (`build_kg.py`) generating `.agent/KNOWLEDGE_GRAPH.md` & `.agent/knowledge-graph.json` (symbols, line numbers, `imported_by` edges). |
| **`self-improve`** | Cross-agent memory (`log_lesson.py` + `lessons.md`) so agents read past root-cause fixes before editing and never repeat mistakes. |
| **`code-reviewer`** | Diff & blast-radius reviewer using the Knowledge Graph, `lessons.md`, and automated checks. |
| **`plan-council`** | Multi-perspective pre-code plan review (Architect, Edge-Case, Security/Performance) before implementation. |
| **`quota-saver`** | Routes simple lookups/edits to lighter models (`flash` / `flash_lite`), slices reads, and prompts `/compact` on long threads. |
| **`animated-web`** | Builds responsive, 60fps CSS/JS animated promo pages with interactive mockups, `IntersectionObserver` reveals, and SEO metadata. |
| **`github-security`** | Pre-commit secret scanning, `.gitignore` hygiene, dependency audits, and signed GitHub Release best practices. |

## Quick Install

```bash
git clone https://github.com/amanawsm/agent-skills.git
cd agent-skills
chmod +x install.sh

# Install globally for Antigravity, Claude, Codex, and OpenCode:
./install.sh all

# Or target a specific tool / current project:
./install.sh antigravity
./install.sh claude
./install.sh opencode
./install.sh project   # installs into ./.agent/skills
```

## Using with ChatGPT / OpenRouter / Any Terminal

1. Generate a Knowledge Graph for your project:
   ```bash
   python3 skills/knowledge-graph/scripts/build_kg.py /path/to/your/project
   ```
2. Add an `AGENTS.md` (or paste `SKILL.md` into your system prompt) telling the model to read `.agent/KNOWLEDGE_GRAPH.md` and `.agent/lessons.md` first.
3. Log new lessons after fixing bugs:
   ```bash
   python3 skills/self-improve/scripts/log_lesson.py \
     --scope both --project /path/to/your/project \
     --category "Build" --title "Short Title" --rule "Root cause and fix."
   ```

## License

MIT
