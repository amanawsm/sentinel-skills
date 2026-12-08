# Contributing to Sentinel Skills

Thank you for helping grow **Sentinel Skills**! Every new skill, language security rule, or parser improvement helps developers across Antigravity, Claude Code, ChatGPT, Codex, OpenCode, and Cursor.

## How to Add a New Skill

1. Create a folder under `skills/<skill-name>/` (lowercase, hyphenated).
2. Add `SKILL.md` with valid YAML frontmatter:
   ```markdown
   ---
   name: your-skill-name
   description: >-
     Clear third-person description of what the skill does and when an agent should activate it.
   ---
   ```
3. Keep scripts zero-dependency (Python 3 stdlib or POSIX shell) whenever possible so they run in any sandbox or terminal.
4. Register your skill in `skills.json` and add a row to `README.md`.
5. Test your scripts and run `security_scan.py` before opening a Pull Request.

## Ideas for Contributions
- **New Language Parsers** in `skills/knowledge-graph/scripts/build_kg.py` (Rust, Ruby, PHP, Swift, C++).
- **New Security Rules** in `skills/security-guard/scripts/security_scan.py`.
- **New Cross-Agent Skills** (e.g., `api-contract-tester`, `docker-hardening`, `db-migration-guard`, `ui-accessibility`).
