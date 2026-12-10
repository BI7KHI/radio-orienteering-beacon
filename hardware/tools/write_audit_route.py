#!/usr/bin/env python3
"""Rewrite the AUDIT connectivity section for the solid-line routing result."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIT = os.path.join(ROOT, "hardware", "docs", "AUDIT.md")
NETS = os.path.join(ROOT, "hardware", "docs", "_work", "_nets.json")

t = open(AUDIT, encoding="utf-8").read()
i = t.find("## 连接状态 / Connectivity")
if i > 0:
    t = t[:i].rstrip() + "\n"

nets = json.load(open(NETS, encoding="utf-8-sig"))
strong = [r for r in nets if r["count"] >= 2]
weak = [r for r in nets if r["count"] <= 1]
none = [r for r in nets if r["name"] == "(none)"]

L = ["## 连接状态 / 实线布线（A* 迷宫路由）", ""]
L.append("- 网络 %d 个：**≥2 脚 %d**，单脚 %d，无网络引脚 %d"
         % (len(nets), len(strong), len(weak), sum(r["count"] for r in none)))
L.append("- 布线方式：`hardware/tools/route_page.py` 在 5 单位栅格上做 A\\* 迷宫布线，"
         "引脚到引脚画实线；同列/同行 ≥3 脚的引脚自动生成汇流排（GND 导轨），"
         "走线仅允许水平/垂直，导线不压其它网络的引脚。")
L.append("")
L.append("| 网络 | 引脚数 |")
L.append("|---|---|")
for r in strong[:12]:
    L.append("| `%s` | %d |" % (r["name"], r["count"]))
L.append("")
L.append("### 验收")
L.append("")
L.append("| 项 | 值 |")
L.append("|---|---|")
L.append("| `format validate` | 六页 **0 error** |")
L.append("| ERC | **0 error / 6 warning**（SHOWDANDLING 1、NETOBJECTONGRID 1、ATTRMATCHCODE 2、CHECKFLOATPIN 2） |")
L.append("| SHOWFLOATING | **0** |")
L.append("| 单脚网络 | %d |" % len(weak))
L.append("")
L.append("### 已知待打磨")
L.append("")
L.append("- 导线上的网络名仍可见（参考工程多为 `valueVisible=false`），局部与小器件重叠；")
L.append("- 少量长回环（GND/+PA35V 导轨绕行较远）；")
L.append("- 每个页面有 0~15 个被邻脚包围的引脚用 20 单位短桩兜底。")
open(AUDIT, "w", encoding="utf-8").write(t + "\n" + "\n".join(L) + "\n")
print("AUDIT rewritten:", len(strong), "strong nets")
