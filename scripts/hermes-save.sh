#!/usr/bin/env bash
# 把学到的东西落盘:commit + push 到当前分支。本地和云端通用。
# 用法: bash scripts/hermes-save.sh "简述学到了什么"
set -euo pipefail
msg="${1:-hermes: save learning}"
branch="$(git rev-parse --abbrev-ref HEAD)"

if git diff --quiet && git diff --cached --quiet; then
  echo "Hermes: 没有需要保存的改动。"
  exit 0
fi

git add -A
git commit -m "hermes: ${msg}"

# 网络失败重试(2s/4s/8s/16s)
for delay in 0 2 4 8 16; do
  [ "$delay" -gt 0 ] && sleep "$delay"
  if git push -u origin "$branch"; then
    echo "Hermes: 已保存并 push 到 origin/$branch。"
    exit 0
  fi
done
echo "Hermes: push 反复失败,请检查网络。已在本地提交,稍后可重试 push。" >&2
exit 1
