"""仓库地址：https://github.com/DarkKandaoMaster/vscode-claude-code-slash-collapse-patch
VSCode Claude Code 斜杠命令折叠补丁

问题：在 VSCode 的 Claude Code 扩展，/goal <一大段文字> 这类带长参数的斜杠命令消息，发出去之后会以完整原文渲染在对话流里，没有折叠按钮，长到一定程度会遮住整个页面。普通消息则会在超过一定高度时自动收起并显示“Show more”。

解法：给该扩展打一个本地补丁，修改 webview 的一处渲染分支，让带长参数的斜杠命令消息，在对话流里变成约 7.5 行高的滚动框，而不是把整页撑满。

用法

python patch.py            # 打补丁
python patch.py --revert   # 还原

然后在 VSCode 里重启扩展生效，比如 Ctrl+Shift+P → Restart Extension Host。

无其他依赖，Python 3 能直接跑。Windows/macOS/Linux 通用。

注意

- 扩展每次更新都会覆盖此修改，更新后重跑一次脚本即可。
- 扩展更新有可能导致补丁打不上。此时就需要修改代码了。可以让你的 AI 修改一下，或者来我仓库更新脚本。
- 非官方，自负风险。

已在 Claude Code for VS Code 2.1.227（2026-08-12）、2.1.288（2026-10-03）上验证可用。
"""

MAX_HEIGHT = "7.5em"  # 默认7.5，想让滚动框更高/更矮改这里

import glob, io, os, re, shutil, sys

EXT_GLOB = os.path.expanduser("~/.vscode/extensions/anthropic.claude-code-*/webview/index.js")
MARK = '"data-slash-collapse":!0'  # 幂等标记

# 匹配： X("div",{className:`${M.userMessage} ${M.slashCommandMessage}`,children:T.text}
# 2.1.288 起 children 被包了一层函数：children:EU(t.text)
ANCHOR = re.compile(
    r'(?P<jsx>[\w$]+)\("div",\{className:`\$\{(?P<mod>[\w$]+)\.userMessage\} '
    r'\$\{(?P=mod)\.slashCommandMessage\}`,children:'
    r'(?P<txt>(?P<fn>[\w$]+\()?[\w$]+\.text(?(fn)\)))\}'
)
# 老版本补丁（没有 MARK）也算已打过
DONE = re.compile(r'slashCommandMessage\}`,children:[\w$]+\("div",\{[^}]*maxHeight')


def patched(m):
    return ('%(jsx)s("div",{className:`${%(mod)s.userMessage} ${%(mod)s.slashCommandMessage}`,'
            'children:%(jsx)s("div",{%(mark)s,style:{maxHeight:"%(h)s",overflowY:"auto"},'
            'children:%(txt)s})}' % dict(m.groupdict(), mark=MARK, h=MAX_HEIGHT))


targets = sorted(glob.glob(EXT_GLOB))
if not targets:
    sys.exit("没找到扩展: " + EXT_GLOB)
failed = False

for path in targets:
    src = io.open(path, encoding="utf-8").read()
    if "--revert" in sys.argv:
        if not os.path.exists(path + ".bak"):
            print("无备份，跳过:", path); continue
        shutil.copy2(path + ".bak", path)
        os.remove(path + ".bak")
        print("已还原:", path); continue
    if MARK in src or DONE.search(src):
        print("已打过补丁，跳过:", path); continue
    hits = ANCHOR.findall(src)
    if len(hits) != 1:
        failed = True
        print("锚点匹配 %d 次（期望 1），扩展代码变了，需要重新定位: %s" % (len(hits), path)); continue
    if not os.path.exists(path + ".bak"):
        shutil.copy2(path, path + ".bak")
    io.open(path, "w", encoding="utf-8").write(ANCHOR.sub(lambda m: patched(m), src))
    print("已打补丁:", path)

print("在 VSCode 里重启扩展生效")
if failed:
    sys.exit(1)
