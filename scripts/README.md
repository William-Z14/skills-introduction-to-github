# Hermes 脚本 & 本地接线

| 脚本 | 何时跑 | 作用 |
|---|---|---|
| `hermes-local-boot.sh` | 本地开机 / 启动 Hermes 时 **一次** | 补 git 身份 → pull 云端最新 → 列出已加载技能 |
| `hermes-sync.sh` | 想手动同步时 | `git pull --ff-only` |
| `hermes-save.sh "说明"` | 学到东西、想立刻存 | commit + push(带网络重试) |
| `hermes-autosave.sh` | 定时 & 关机前(自动) | 有改动才 commit + push,否则静默 |

> 云端(关机接管)那半边不用配:fresh clone + SessionStart hook 已自动同步。
> 下面只配**本地**,配完整套就无缝了。

## 一次性接线(挑你系统对应的)

先把仓库 clone 到本地,并确认在 `claude/hermes-telegram-remote-learning-ep0ull` 分支
(或你们约定的主分支)。下面假设仓库在 `~/hermes`。

### macOS(launchd:开机启动 + 每 10 分钟自动保存)

开机同步 —— `~/Library/LaunchAgents/com.hermes.boot.plist`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
  <key>Label</key><string>com.hermes.boot</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>/Users/你/hermes/scripts/hermes-local-boot.sh</string></array>
  <key>RunAtLoad</key><true/>
</dict></plist>
```
每 10 分钟自动保存 —— `~/Library/LaunchAgents/com.hermes.autosave.plist`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
  <key>Label</key><string>com.hermes.autosave</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>/Users/你/hermes/scripts/hermes-autosave.sh</string></array>
  <key>StartInterval</key><integer>600</integer>
</dict></plist>
```
加载:`launchctl load ~/Library/LaunchAgents/com.hermes.*.plist`

### Linux(systemd 用户级)

开机同步 —— `~/.config/systemd/user/hermes-boot.service`:
```ini
[Unit]
Description=Hermes boot sync
[Service]
Type=oneshot
ExecStart=/bin/bash %h/hermes/scripts/hermes-local-boot.sh
[Install]
WantedBy=default.target
```
每 10 分钟自动保存 —— 建 `hermes-autosave.service`(Type=oneshot,ExecStart 指向 autosave)
+ `hermes-autosave.timer`(`OnUnitActiveSec=10min`)。
启用:`systemctl --user enable --now hermes-boot.service hermes-autosave.timer`

### 最省事(任何系统):手动两句

不想配后台任务也行,养成习惯即可:
```bash
bash scripts/hermes-local-boot.sh      # 开机第一件事
bash scripts/hermes-save.sh "学到了X"  # 学完随手存
```

## 关机前不丢东西

autosave 定时器已经兜底(每 10 分钟存一次)。想更保险,可在关机脚本里加一句
`bash ~/hermes/scripts/hermes-autosave.sh`,确保最后一批学习成果也 push 上去。
