# VSCode Claude Code 斜杠命令折叠补丁：让长斜杠命令消息不再撑满整页

> **本仓库已经完成了使命。**
>
> 从 Claude Code for VS Code **v2.1.309**（2026-10-22 发布）起，官方已修复此问题。长斜杠命令消息现在和普通消息一样折叠在“Show more”后面，可以展开、收起。见[官方发布记录](https://github.com/anthropics/claude-code/releases/tag/v2.1.309)和 [issue #97469](https://github.com/anthropics/claude-code/issues/97469)。
>
> 如果你的扩展版本 ≥ 2.1.309，不需要也不应该打这个补丁；如果之前打过补丁，扩展更新时会自动覆盖，不需要管这个补丁。
>
> 本仓库保留作存档，不再维护。以下为原 README。

**问题**：在 VSCode 的 Claude Code 扩展，`/goal <一大段文字>` 这类带长参数的斜杠命令消息，发出去之后会以完整原文渲染在对话流里，没有折叠按钮，长到一定程度会遮住整个页面。普通消息则会在超过一定高度时自动收起并显示“Show more”。

**解法**：给该扩展打一个本地补丁，修改 webview 的一处渲染分支，让带长参数的斜杠命令消息，在对话流里变成约 7.5 行高的滚动框，而不是把整页撑满。

| 打补丁前 | 打补丁后 |
|---|---|
| ![before](before.png) | ![after](after.png) |

## 用法

```
python patch.py            # 打补丁
python patch.py --revert   # 还原
```

然后在 VSCode 里重启扩展生效，比如 `Ctrl+Shift+P` → `Restart Extension Host`。

无其他依赖，Python 3 能直接跑。Windows/macOS/Linux 通用。

## 脚本行为

- 幂等：已打过补丁就跳过，重复跑不会叠加。
- 只改这一个文件：`~/.vscode/extensions/anthropic.claude-code-*/webview/index.js`，不碰 CLI、会话数据和任何项目文件。
- 只认标准 VSCode 的扩展目录。VSCode Insiders（`~/.vscode-insiders`）、Cursor、Remote/WSL（`~/.vscode-server`）都不在查找范围内，在这些环境下会报“没找到扩展”，需要自己改脚本头部的 `EXT_GLOB`。
- 首次自动备份为同目录 `index.js.bak`，`--revert` 从它还原并删除备份。
- 锚点匹配数不等于 1 就报错退出（exit 1），绝不乱改。
- 锚点是正则，minify 后的变量名每次构建都变也照样命中；靠的是 CSS 类名 `slashCommandMessage` 和属性名 `.text`，这两样跨版本稳定。

## 注意

- **扩展每次更新都会覆盖此修改**，更新后重跑一次脚本即可。
- **扩展更新有可能导致补丁打不上**。此时就需要修改代码了。可以让你的 AI 修改一下，或者来我仓库更新脚本。
- 非官方，自负风险。
