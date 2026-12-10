#!/usr/bin/env python3
"""Append/refresh the connectivity section of hardware/docs/AUDIT.md."""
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

L = ["## 连接状态 / Connectivity", ""]
L.append("- 网络 %d 个：**≥2 脚 %d**（本轮修复前 55），单脚 %d，无网络引脚 %d"
         % (len(nets), len(strong), len(weak), sum(r["count"] for r in none)))
L.append("- 画布只保留跨页网络名（CLK_3V5 / KEY_3V5 等），其余网络由一条折线直接连通，不显示标签。")
L.append("")
L.append("| 网络 | 引脚数 |")
L.append("|---|---|")
for r in strong[:12]:
    L.append("| `%s` | %d |" % (r["name"], r["count"]))
L.append("")
L.append("### 修复方法")
L.append("")
L.append("`hardware/tools/rewire_plan.py`：把导线段、引脚、电源符号按几何聚成连通分量；"
         "每个分量用一条折线（允许回折）覆盖全部端点，端点即引脚，所以不需要网络名也能连通。"
         "`gen_apply.py` 生成每页“删旧线 + 按分量重画”的脚本。")
L.append("")
L.append("| 指标 | 修复前 | 修复后 |")
L.append("|---|---|---|")
L.append("| ≥2 脚网络 | 55 | **%d** |" % len(strong))
L.append("| GND 引脚 | 80 | %d |" % next((r["count"] for r in nets if r["name"] == "GND"), 0))
L.append("| 画布网络标签 | 满屏 | 仅跨页 2 条 |")
L.append("")
L.append("### 仍待处理")
L.append("")
L.append("- `sch_Drc.check` 仍报大量 `SHOWFLOATING`（引脚无导线端点），其中多数是 ESP32 未用 IO 的悬空短桩；"
         "正确处置是对这些脚 `setNoConnect`（画绿叉）而不是留悬空线。")
L.append("- D1.1（TVS 阴极）已并入 F1.2+Q1.2；C6.2（自举电容 SW 侧）仍悬空，需补线。")

open(AUDIT, "w", encoding="utf-8").write(t + "\n" + "\n".join(L) + "\n")
print("AUDIT updated:", len(strong), "strong nets")
