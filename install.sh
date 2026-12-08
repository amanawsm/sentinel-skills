#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_DIR/skills"
TARGET="${1:-all}"

install_to() {
  local dest="$1"
  mkdir -p "$dest"
  for skill in "$SKILLS_SRC"/*; do
    [ -d "$skill" ] || continue
    local name
    name="$(basename "$skill")"
    rm -rf "$dest/$name"
    cp -R "$skill" "$dest/$name"
  done
  echo "✓ Installed $(ls -1 "$SKILLS_SRC" | wc -l | tr -d ' ') skills to $dest"
}

case "$TARGET" in
  antigravity) install_to "$HOME/.gemini/config/skills" ;;
  claude)      install_to "$HOME/.claude/skills" ;;
  codex)       install_to "$HOME/.codex/skills" ;;
  opencode)    install_to "$HOME/.config/opencode/skills" ;;
  project)     install_to "$(pwd)/.agent/skills" ;;
  all)
    install_to "$HOME/.gemini/config/skills"
    install_to "$HOME/.claude/skills"
    install_to "$HOME/.codex/skills"
    install_to "$HOME/.config/opencode/skills"
    ;;
  *)
    echo "Usage: ./install.sh [all|antigravity|claude|codex|opencode|project]"
    exit 1
    ;;
esac
