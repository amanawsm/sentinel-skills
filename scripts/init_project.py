#!/usr/bin/env python3
"""
Centralized Project Bootstrapper for Sentinel Skills.
Connects any new or existing repository to:
  1. Project Knowledge Graph (.agent/KNOWLEDGE_GRAPH.md + knowledge-graph.json)
  2. Project + Global Lessons (.agent/lessons.md + ~/.gemini/config/skills/self-improve/references/lessons.md)
  3. Universal AGENTS.md (Antigravity, Claude, ChatGPT, Codex, OpenCode, Cursor)
  4. Initial Pre-Change Security Baseline (security_scan.py)
"""
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BUILD_KG = ROOT_DIR / "skills" / "knowledge-graph" / "scripts" / "build_kg.py"
SEC_SCAN = ROOT_DIR / "skills" / "security-guard" / "scripts" / "security_scan.py"

AGENTS_TEMPLATE = """# {name} — Agent Instructions (Universal)

Works across Antigravity, Claude, ChatGPT, Codex, Cursor, OpenCode, and OpenRouter agents.

1. **Read the Knowledge Graph first**: Open `.agent/KNOWLEDGE_GRAPH.md` (or `.agent/knowledge-graph.json`) to jump straight to exact files, symbols, and line numbers.
2. **Read centralized + local lessons first**: Open `~/.gemini/config/skills/self-improve/references/lessons.md` and `.agent/lessons.md` before editing so past mistakes are never repeated.
3. **Run security gate before editing/committing**:
   `python3 ~/.gemini/config/skills/security-guard/scripts/security_scan.py --path .`
4. **Grow the centralized knowledge base**: When you fix a new bug or build issue, log it with:
   `python3 ~/.gemini/config/skills/self-improve/scripts/log_lesson.py --scope both --project . --category <Cat> --title "<Title>" --rule "<Fix>"`
   and refresh `.agent/KNOWLEDGE_GRAPH.md` with:
   `python3 ~/.gemini/config/skills/knowledge-graph/scripts/build_kg.py .`
"""


def main():
    project = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    agent_dir = project / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate Knowledge Graph
    subprocess.run([sys.executable, str(BUILD_KG), str(project)], check=True)

    # 2. Initialize project lessons.md if missing
    lessons_file = agent_dir / "lessons.md"
    if not lessons_file.exists():
        lessons_file.write_text(f"# {project.name} Learned Lessons\n\n", encoding="utf-8")
        print(f"Initialized {lessons_file}")

    # 3. Write universal AGENTS.md if missing
    agents_file = project / "AGENTS.md"
    if not agents_file.exists():
        agents_file.write_text(AGENTS_TEMPLATE.format(name=project.name), encoding="utf-8")
        print(f"Created {agents_file}")

    # 4. Run security baseline (non-fatal during bootstrap)
    res = subprocess.run([sys.executable, str(SEC_SCAN), "--path", str(project)], check=False)
    print(f"Bootstrap complete for {project.name} (security scan exit={res.returncode}).")


if __name__ == "__main__":
    main()
