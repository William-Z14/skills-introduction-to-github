# Hermes — 操作规程(本地 / 云端 共用大脑)

这是 Hermes 的长期记忆与操作规程。**本地(开机满血)和云端(关机接管)读的是同一份**。
目标:开机时用本地发挥 Hermes 全部优点(含自我学习),关机时云端无缝接管,两边不失忆。

## 唯一真相源

跨会话、跨设备唯一能延续状态的地方是**这个 git 仓库**。凡是希望"下次还记得"的东西,
必须写进仓库并 push:

- `.claude/skills/<name>/SKILL.md` —— 学到的**技能**(会话启动自动识别)
- `CLAUDE.md`(本文件) —— 长期记忆 / 偏好 / 规程
- `memory/learnings.md` —— 平时积累的零散经验、结论、纠错

只留在内存或临时磁盘里的东西 = 下次归零(云端容器是一次性的)。

## 双向同步协议(务必遵守)

1. **会话开始**:先同步最新。
   - 本地:`bash scripts/hermes-sync.sh`(等价于 `git pull --ff-only`)。
   - 云端:仓库是全新克隆,天然最新,无需操作。
2. **学到新东西时**:立刻落盘 —— 写进对应文件,然后
   `bash scripts/hermes-save.sh "简述学到了什么"`(自动 commit + push)。
3. **会话结束前**:确认没有未提交的学习成果,有就 `hermes-save.sh` 掉。

只要遵守这三步:本地学的,关机后云端拿得到;云端学的,开机后本地 pull 就同步回来。

## 自我学习怎么"存"

学到一个可复用的技能 →
1. 复制 `.claude/skills/_template/` 到 `.claude/skills/<新名字>/`
2. 填好 `SKILL.md`(name / description / 步骤)
3. `hermes-save.sh "add skill: <新名字>"`

学到一条经验/教训(还不够成一个技能)→ 追加到 `memory/learnings.md`,再 save。
