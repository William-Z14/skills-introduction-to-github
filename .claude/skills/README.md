# Hermes 技能库

Hermes 自我学习产出的技能都放这里。每个技能一个子目录,里面一个 `SKILL.md`。
仓库里的技能会在会话启动时被自动识别 —— 因此**只要 push 进来,本地和云端下次都能用**。

## 新增一个技能

```bash
cp -r .claude/skills/_template .claude/skills/我的技能名
# 编辑 .claude/skills/我的技能名/SKILL.md
bash scripts/hermes-save.sh "add skill: 我的技能名"
```

## SKILL.md 结构

顶部是 YAML frontmatter(`name` + `description`),下面是正文步骤。
`description` 要写清"**什么时候该用这个技能**",触发才准。见 `_template/SKILL.md`。
