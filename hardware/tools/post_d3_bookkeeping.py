#!/usr/bin/env python3
"""Post-D3-fix bookkeeping: netlist snapshot, AUDIT F-7, spec R-09 status."""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "hardware", "docs")

# 1) netlist snapshot
d = json.loads(open(os.path.join(DOCS, "_work", "_nets_round8.json"), encoding="utf-8-sig").read())["value"]
out = {
    "project": "ARDF-Beacon-HW", "version": "V1.0", "date": "2026-12-11",
    "source": "sch_Netlist.getNetlist(JLCEDA) after F-1..F-7 fixes",
    "netCount": len(d), "pinCount": sum(r["count"] for r in d),
    "singlePinNets": [r["name"] for r in d if r["count"] == 1],
    "nets": [{"name": r["name"], "count": r["count"], "pins": sorted(r["pins"])} for r in d],
}
json.dump(out, open(os.path.join(DOCS, "NETLIST-V1.0.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("netlist", out["netCount"], "nets /", out["pinCount"], "pins")

# 2) AUDIT: append F-7 row after the F-6 row
p = os.path.join(DOCS, "AUDIT.md")
t = io.open(p, encoding="utf-8").read()
row = "| F-7 | **D3 B5819W 方向反接**（A 在 +5V、K 在 VBUS → 电流 +5V→VBUS 倒灌） | USB 供电倒灌/保护失效 | 镜像器件：A→VBUS、K→+5V | D3.1(K)=+5V、D3.2(A)=USB_VBUS_DEV |\r\n"
if "F-7" not in t:
    anchor = "| F-6 |"
    idx = t.find(anchor)
    end = t.find("\r\n", idx)
    if end < 0:
        end = t.find("\n", idx)
    t = t[: end + 1] + row + t[end + 1 :]
    io.open(p, "w", encoding="utf-8").write(t)
    print("AUDIT F-7 appended")

# 3) spec: R-09 -> fixed
sp = os.path.join(DOCS, "SCHEMATIC-DESIGN-SPEC.md")
s = io.open(sp, encoding="utf-8").read()
s = s.replace(
    "| R-09 | 🟡 中 | D3 B5819W 阴阳极反接（+5V→USB 导通） | 调转方向 |",
    "| R-09 | ✅ 已修 | D3 B5819W 阴阳极反接（+5V→USB 导通） | 本轮 F-7：镜像后 A→VBUS、K→+5V |",
)
s = s.replace("**109 网络 / 0 单脚网 / DRC 0 / 7 页 format validate 0 error**",
              "**109 网络 / 0 单脚网 / DRC 0 / 7 页 format validate 0 error**（含 F-7 修复后复验）")
io.open(sp, "w", encoding="utf-8").write(s)
print("spec updated")
