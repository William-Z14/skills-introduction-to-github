#!/usr/bin/env python3
"""
Hermes —— 能自我学习的 Telegram bot 本体(你自己拥有的那具身体)。

它做三件事:
  1. 每次回答前,从这个 git 仓库加载「大脑」(CLAUDE.md + 技能 + 记忆)。
  2. 用 Claude 回答用户,并带上工具,让它能「自己加知识/技能」。
  3. 学到的东西通过工具写进仓库并 push —— 本地/云端下次都记得。

依赖:anthropic, requests(见 requirements.txt)
环境变量(见 .env.example):
  TELEGRAM_BOT_TOKEN   —— @BotFather 给的 token
  ANTHROPIC_API_KEY    —— Claude API key
  HERMES_MODEL         —— 可选,默认 claude-opus-4-8
  HERMES_EFFORT        —— 可选,low|medium|high|xhigh|max,默认 high
"""
import os
import subprocess
import pathlib
import html
import anthropic
import requests

# ---------- 路径:bot.py 在 hermes/,仓库根在上一级 ----------
REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / ".claude" / "skills"
LEARNINGS = REPO_ROOT / "memory" / "learnings.md"
CLAUDE_MD = REPO_ROOT / "CLAUDE.md"
SAVE_SH = REPO_ROOT / "scripts" / "hermes-save.sh"

MODEL = os.environ.get("HERMES_MODEL", "claude-opus-4-8")
EFFORT = os.environ.get("HERMES_EFFORT", "high")
TG_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TG_API = f"https://api.telegram.org/bot{TG_TOKEN}"

client = anthropic.Anthropic()  # 读 ANTHROPIC_API_KEY

# 每个 chat 的对话历史(内存内,进程重启即清空 —— 长期记忆靠仓库,不靠这里)
HISTORY: dict[int, list] = {}


# ---------- 大脑:从仓库加载 ----------
def load_brain() -> str:
    """把 CLAUDE.md + 所有技能 + 学习积累拼成 system prompt。"""
    parts = ["你是 Hermes,一个能自我学习的助手。下面是你的长期记忆与技能库。"]

    if CLAUDE_MD.exists():
        parts.append("## 操作规程(CLAUDE.md)\n" + CLAUDE_MD.read_text(encoding="utf-8"))

    skills = sorted(SKILLS_DIR.glob("*/SKILL.md")) if SKILLS_DIR.exists() else []
    skills = [s for s in skills if s.parent.name != "_template"]
    if skills:
        blocks = []
        for s in skills:
            blocks.append(f"### 技能:{s.parent.name}\n" + s.read_text(encoding="utf-8"))
        parts.append("## 已学会的技能\n" + "\n\n".join(blocks))

    if LEARNINGS.exists():
        parts.append("## 学习积累(memory/learnings.md)\n" + LEARNINGS.read_text(encoding="utf-8"))

    parts.append(
        "## 自我学习守则\n"
        "- 学到可复用的经验/教训 → 调用 save_learning 落盘。\n"
        "- 学到一个成型的技能(有触发场景+步骤)→ 调用 add_skill 落盘。\n"
        "- 只有真正值得「下次还记得」的才存;闲聊不用存。\n"
        "- 你没有生成图片/上网等能力时,如实说,别硬编造。"
    )
    return "\n\n".join(parts)


# ---------- 工具:让 Hermes 能改自己的大脑 ----------
def git_save(msg: str) -> str:
    """commit + push 学习成果。优先用 scripts/hermes-save.sh,回退到直接 git。"""
    try:
        if SAVE_SH.exists():
            r = subprocess.run(
                ["bash", str(SAVE_SH), msg],
                cwd=REPO_ROOT, capture_output=True, text=True, timeout=120,
            )
            return (r.stdout + r.stderr).strip() or "saved"
        subprocess.run(["git", "add", "-A"], cwd=REPO_ROOT, check=True)
        subprocess.run(["git", "commit", "-m", f"hermes: {msg}"], cwd=REPO_ROOT, check=True)
        subprocess.run(["git", "push"], cwd=REPO_ROOT, check=True)
        return "saved (direct git)"
    except Exception as e:  # noqa: BLE001
        return f"保存失败: {e}"


def tool_save_learning(text: str) -> str:
    LEARNINGS.parent.mkdir(parents=True, exist_ok=True)
    if not LEARNINGS.exists():
        LEARNINGS.write_text("# Hermes 学习积累\n", encoding="utf-8")
    from datetime import date
    with LEARNINGS.open("a", encoding="utf-8") as f:
        f.write(f"\n- [{date.today().isoformat()}] {text}")
    return git_save(f"learn: {text[:60]}")


def tool_add_skill(name: str, description: str, steps: str) -> str:
    safe = "".join(c for c in name if c.isalnum() or c in "-_").strip("-_")
    if not safe:
        return "技能名非法。"
    d = SKILLS_DIR / safe
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(
        f"---\nname: {safe}\ndescription: {description}\n---\n\n# {safe}\n\n{steps}\n",
        encoding="utf-8",
    )
    return git_save(f"add skill: {safe}")


TOOLS = [
    {
        "name": "save_learning",
        "description": "把一条可复用的经验/教训/纠错永久存进仓库,下次会话(本地或云端)都能读到。仅在学到真正值得记住的东西时调用。",
        "input_schema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "要记住的内容,一句话讲清"}},
            "required": ["text"],
        },
    },
    {
        "name": "add_skill",
        "description": "把一个成型的、可复用的技能永久存进仓库(下次会话自动加载)。用于有明确触发场景和操作步骤的技能。",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "技能名(英文/数字/连字符)"},
                "description": {"type": "string", "description": "什么时候该用这个技能(触发场景,越具体越好)"},
                "steps": {"type": "string", "description": "操作步骤,markdown"},
            },
            "required": ["name", "description", "steps"],
        },
    },
]

DISPATCH = {
    "save_learning": lambda i: tool_save_learning(i["text"]),
    "add_skill": lambda i: tool_add_skill(i["name"], i["description"], i["steps"]),
}


# ---------- 回答一条消息(带工具循环) ----------
def answer(chat_id: int, user_text: str) -> str:
    system = load_brain()  # 每条消息都重新加载,保证学到的立刻生效
    msgs = HISTORY.setdefault(chat_id, [])
    msgs.append({"role": "user", "content": user_text})

    for _ in range(6):  # 最多 6 轮工具调用,防死循环
        resp = client.messages.create(
            model=MODEL,
            max_tokens=8000,
            system=system,
            thinking={"type": "adaptive"},
            output_config={"effort": EFFORT},
            tools=TOOLS,
            messages=msgs,
        )
        msgs.append({"role": "assistant", "content": resp.content})

        if resp.stop_reason == "refusal":
            return "(抱歉,这个请求我没法处理。)"

        if resp.stop_reason != "tool_use":
            texts = [b.text for b in resp.content if b.type == "text"]
            return "\n".join(texts).strip() or "(空回复)"

        results = []
        for b in resp.content:
            if b.type == "tool_use":
                try:
                    out = DISPATCH[b.name](b.input)
                except Exception as e:  # noqa: BLE001
                    out = f"工具出错: {e}"
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": str(out)})
        msgs.append({"role": "user", "content": results})

    return "(想了太多轮,先停一下。)"


# ---------- Telegram 长轮询 ----------
def send(chat_id: int, text: str) -> None:
    for i in range(0, len(text), 4000):  # Telegram 单条上限 4096
        requests.post(
            f"{TG_API}/sendMessage",
            json={"chat_id": chat_id, "text": text[i:i + 4000]},
            timeout=30,
        )


def main() -> None:
    print(f"Hermes 上线。模型={MODEL} effort={EFFORT} 仓库={REPO_ROOT}")
    offset = None
    while True:
        try:
            r = requests.get(
                f"{TG_API}/getUpdates",
                params={"timeout": 50, "offset": offset},
                timeout=60,
            ).json()
        except requests.RequestException as e:
            print("getUpdates 出错,稍后重试:", e)
            continue

        for upd in r.get("result", []):
            offset = upd["update_id"] + 1
            msg = upd.get("message") or {}
            text = msg.get("text")
            chat = msg.get("chat", {}).get("id")
            if not text or chat is None:
                continue
            if text.strip() in ("/start", "/help"):
                send(chat, "我是 Hermes。直接聊天即可。我会把学到的东西存进大脑仓库,下次还记得。")
                continue
            try:
                send(chat, answer(chat, text))
            except Exception as e:  # noqa: BLE001
                send(chat, f"出错了:{html.escape(str(e))}")


if __name__ == "__main__":
    main()
