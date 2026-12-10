#!/usr/bin/env python3
"""Rewrite the AUDIT connectivity/DRC section for the hybrid wiring result."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIT = os.path.join(ROOT, "hardware", "docs", "AUDIT.md")
NETS = os.path.join(ROOT, "hardware", "docs", "_work", "_nets.json")

t = open(AUDIT, encoding="utf-8").read()
i = t.find("## 连接状态")
if i > 0:
    t = t[:i].rstrip() + "\n"

nets = json.load(open(NETS, encoding="utf-8-sig"))
strong = [r for r in nets if r["count"] >= 2]
weak = [r for r in nets if r["count"] <= 1]

L = ["## 连接状态 / 混合布线（局部实线 + 网络标签）", ""]
L.append("- 网络 %d 个：**≥2 脚 %d**，单脚 %d" % (len(nets), len(strong), len(weak)))
L.append("- 规则：引脚包围盒跨度 ≤200 且 ≤4 个脚的网络用 A\\* 实线；其余用网络标签")
L.append("  （20 单位短桩带网名），同列/行 ≥3 脚的引脚自动生成汇流排。")
L.append("- 器件体（含两端器件的本体）设为布线禁区，导线不再穿件。")
L.append("")
L.append("| 网络 | 引脚数 |")
L.append("|---|---|")
for r in strong[:12]:
    L.append("| `%s` | %d |" % (r["name"], r["count"]))
L.append("")
L.append("### DRC 收口")
L.append("")
L.append("| 项 | 修前 | 修后 |")
L.append("|---|---|---|")
L.append("| ERC error | 0 | 0 |")
L.append("| ERC warning | 8 | **1** |")
L.append("| SHOWDANDLING（悬空线） | 1 | 0 |")
L.append("| NETOBJECTONGRID（离栅格） | 3 | 0 |")
L.append("| CHECKFLOATPIN（引脚悬空） | 2 条规则 / 44 脚 | 0 |")
L.append("| ATTRMATCHCODE（属性与料号不符） | 2 条规则 / 40 件 | 1 条规则 / 26 件 |")
L.append("")
L.append("处理方式：40 件 `replace()` 重新绑定库器件刷新属性；45 个未接引脚 `setNoConnect`；")
L.append("删掉 1 根悬空导线；L1 归到 5 单位栅格后重布。")
L.append("")
L.append("**剩余 1 条 ATTRMATCHCODE**：这 26 件的 `Name` 属性存的是厂商型号（MPN）而")
L.append("`partId` 也是 MPN，与供应商编号（LCSC）不一致。API 无法改 `partId`/属性值，")
L.append("需在编辑器「器件标准化」面板一键同步。名单：")
L.append("")
L.append("`C2 C5 C6 U3 R21 C22 C23 Y2 C12 J4 R13 R14 C16 C18 C20 C25 C33 C34 C36 C37 C38 J6 R12 R9 C61 C62`")
open(AUDIT, "w", encoding="utf-8").write(t + "\n" + "\n".join(L) + "\n")
print("AUDIT rewritten")
