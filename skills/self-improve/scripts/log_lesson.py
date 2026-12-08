#!/usr/bin/env python3
"""
Append a deduplicated lesson to global (~/.gemini/config/knowledge/lessons.md)
and/or project (<root>/.agent/lessons.md) knowledge bases.
Works in any terminal, Antigravity, Claude, ChatGPT, or OpenRouter workflow.
"""
import argparse
from datetime import date
from pathlib import Path

GLOBAL_LESSONS = Path(__file__).resolve().parent.parent / "references" / "lessons.md"


def append_lesson(target_file: Path, category: str, title: str, rule: str):
    target_file.parent.mkdir(parents=True, exist_ok=True)
    if not target_file.exists():
        target_file.write_text("# Learned Engineering Lessons\n\n", encoding="utf-8")

    existing = target_file.read_text(encoding="utf-8")
    if title.lower() in existing.lower():
        print(f"Lesson already recorded in {target_file}: {title}")
        return

    entry = f"- **[{category}] {title}** ({date.today().isoformat()}): {rule.strip()}\n"
    target_file.write_text(existing.rstrip() + "\n" + entry, encoding="utf-8")
    print(f"Logged lesson to {target_file}: {title}")


def main():
    parser = argparse.ArgumentParser(description="Log a reusable engineering lesson.")
    parser.add_argument("--scope", choices=["global", "project", "both"], default="project")
    parser.add_argument("--project", default=".")
    parser.add_argument("--category", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--rule", required=True)
    args = parser.parse_args()

    if args.scope in ("global", "both"):
        append_lesson(GLOBAL_LESSONS, args.category, args.title, args.rule)
    if args.scope in ("project", "both"):
        proj_file = Path(args.project).resolve() / ".agent" / "lessons.md"
        append_lesson(proj_file, args.category, args.title, args.rule)


if __name__ == "__main__":
    main()
