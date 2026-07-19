#!/usr/bin/env bash
# 会话开始时同步最新学习成果(主要给本地用;云端是全新克隆无需运行)。
set -euo pipefail
branch="$(git rev-parse --abbrev-ref HEAD)"
echo "Hermes: 从 origin/$branch 同步最新..."
if git pull --ff-only origin "$branch"; then
  echo "Hermes: 已同步到最新。"
else
  echo "Hermes: 无法快进(本地与远程分叉),请手动处理后再继续。" >&2
  exit 1
fi
