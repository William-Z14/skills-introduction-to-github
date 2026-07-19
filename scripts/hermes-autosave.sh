#!/usr/bin/env bash
# 自动落盘:有未提交的学习成果就 commit + push,没有就静默退出。
# 适合挂到「定时器」和「关机前」,这样即使忘了手动保存也不会丢。
# 用法: bash scripts/hermes-autosave.sh
set -euo pipefail
cd "$(dirname "$0")/.."

if git diff --quiet && git diff --cached --quiet && [ -z "$(git status --porcelain)" ]; then
  exit 0   # 没有改动,静默
fi

ts="$(date '+%Y-%m-%d %H:%M')"
bash scripts/hermes-save.sh "autosave @ ${ts}"
