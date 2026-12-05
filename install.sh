#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-antigravity}"
WORKSPACE="${2:-}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_SKILL="${SCRIPT_DIR}/skills/cs-research-skill"

if [[ ! -d "${SRC_SKILL}" ]]; then
  echo "ERROR: Skill source not found at ${SRC_SKILL}" >&2
  exit 1
fi

case "${TARGET}" in
  antigravity)
    if [[ -n "${WORKSPACE}" ]]; then
      DEST_ROOT="${WORKSPACE}/.agents/skills"
    else
      DEST_ROOT="${HOME}/.gemini/config/skills"
    fi
    ;;
  claude)
    DEST_ROOT="${WORKSPACE:+${WORKSPACE}/.claude/skills}"
    DEST_ROOT="${DEST_ROOT:-${HOME}/.claude/skills}"
    ;;
  codex)
    DEST_ROOT="${CODEX_HOME:-${HOME}/.codex}/skills"
    ;;
  cursor)
    DEST_ROOT="${WORKSPACE:+${WORKSPACE}/.cursor/skills}"
    DEST_ROOT="${DEST_ROOT:-${HOME}/.cursor/skills}"
    ;;
  *)
    echo "Usage: $0 [antigravity|claude|codex|cursor] [optional-workspace-dir]" >&2
    exit 2
    ;;
esac

mkdir -p "${DEST_ROOT}"
rm -rf "${DEST_ROOT}/cs-research-skill"
cp -R "${SRC_SKILL}" "${DEST_ROOT}/cs-research-skill"
echo "Installed cs-research-skill to: ${DEST_ROOT}/cs-research-skill"
