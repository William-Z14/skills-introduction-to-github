#!/usr/bin/env bash
# 本地开机/启动 Hermes 时跑一次:确保身份、拉取云端期间的学习成果、列出已加载技能。
# 用法: bash scripts/hermes-local-boot.sh
set -euo pipefail
cd "$(dirname "$0")/.."   # 切到仓库根目录

echo "==== Hermes 本地启动 ===="

# 1) 保证 git 身份存在(第一次用会自动补上)
if [ -z "$(git config user.email || true)" ]; then
  git config user.email "zhangweilun2009@gmail.com"
  git config user.name  "Hermes"
fi

# 2) 拉取关机期间云端学到的东西
echo "-- 同步云端最新 --"
bash scripts/hermes-sync.sh || echo "Hermes: 同步失败,先用本地版本继续。"

# 3) 列出当前已加载的技能,确认大脑到位
echo "-- 已加载技能 --"
if ls .claude/skills/*/SKILL.md >/dev/null 2>&1; then
  for f in .claude/skills/*/SKILL.md; do
    name="$(sed -n 's/^name:[[:space:]]*//p' "$f" | head -1)"
    echo "   • ${name:-$(basename "$(dirname "$f")")}"
  done
else
  echo "   (还没有技能,复制 .claude/skills/_template 开始积累)"
fi

echo "==== 就绪。学到东西记得 hermes-save.sh 落盘 ===="
