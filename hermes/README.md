# 你自己拥有的 Hermes(能自我学习的 Telegram bot)

这是「聪明版」Hermes 的**身体**——你说了算的那具。它接 Claude 当脑,读这个仓库当记忆,
学到东西能自己写回仓库。开机本地跑、关机换服务器跑,都是同一个仓库,不失忆。

## 它凭什么会自我学习

| 能力 | 怎么实现 |
|---|---|
| 记得住 | 每条消息都从仓库重新加载 `CLAUDE.md` + `.claude/skills/*` + `memory/learnings.md` 当大脑 |
| 自己长知识 | 内置 `save_learning` 工具 → 写进 `memory/learnings.md` 并 push |
| 自己长技能 | 内置 `add_skill` 工具 → 建 `.claude/skills/<名字>/SKILL.md` 并 push |
| 跨设备不失忆 | 所有学习成果都 commit+push 到这个 git 仓库 |

> 想再长「生成图片/上网」这类**真能力**,就是在 `bot.py` 的 `TOOLS` 里加一个新工具
> (调对应 API)——这正是「能力型自我学习」:改自己的身体代码。现在你能改了。

## 跑起来(3 步)

```bash
# 1) 装依赖
pip install -r hermes/requirements.txt

# 2) 配 token / key
cp hermes/.env.example hermes/.env
# 编辑 hermes/.env 填好 TELEGRAM_BOT_TOKEN 和 ANTHROPIC_API_KEY
set -a; . ./hermes/.env; set +a

# 3) 启动
python hermes/bot.py
```

在 Telegram 里找你的 bot 发消息即可。让它「记住 XXX」或「学会 XXX」,它会存进仓库。

## 部署到哪

- **开机本地**:上面 3 步在你电脑上跑,`git pull` 拿最新大脑。
- **关机云端**:把这个仓库 clone 到一台小服务器/云主机,同样 3 步跑起来,
  用 `systemd` 或 `nohup python hermes/bot.py &` 常驻。两边同一个仓库 → 不失忆。

> 一台机器跑一个实例就行(Telegram 长轮询,多实例会抢消息)。开机切本地、关机切云端,
> 一次只开一个。

## 加真能力(以后想扩展时)

在 `bot.py` 里:
1. 写一个函数(比如调图像生成 API);
2. 在 `TOOLS` 里加它的定义,在 `DISPATCH` 里挂上;
3. commit + push。下次启动就带着新能力了。
