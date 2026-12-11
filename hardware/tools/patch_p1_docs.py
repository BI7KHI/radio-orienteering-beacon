import io

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"

# 1) P1 plan execution record
p = ROOT + r"\hardware\docs\P1-REWORK-PLAN.md"
t = io.open(p, encoding="utf-8").read()
add = """

---

## 8. 执行记录（2026-12-11 已落图）

| 步骤 | 结果 |
|---|---|
| 拆除 U11/L1/R48/R49/R50/R51/R52/C50（8 件）与 30 段旧线 | ✅ 完成；J10 D+/D− 标 No-Connect（PD 口只供电，编程走 USB1） |
| 新增 **BQ25792（U11）**、**CH224Q（U13）**、L1 1.5 µH、R53–R59、C55–C70（共 26 件） | ✅ 全部放入 P1 右侧，引脚按网络名短桩连接（`wire.net`） |
| PROG 电阻定为 **10.5 kΩ**（R59） | ✅ 手册表 9-1：10.5 kΩ = 3S + 1.5 MHz；表 9-2：POR 默认 **12.6 V / 1 A / VSYSMIN 9 V**，**不依赖固件即可充电** |
| 修正 R58（100 Ω）、C57/C58（47 nF） | ✅ 删除重放后重新打桩 |
| 复验 | **114 网络 / 0 单脚网 / 7 页 validate 0 error**；DRC 仅 1 条 `ATTRMATCHCODE` 警告（8 个新器件与库器件编号差异，属预期） |
| BOM | 93 行 / 197 位号，新料号全部入 BOM（U11=C2862876、U13=C46061833、R53=C601097、R59=C325663…） |
| 待办 | ① P1 版图布局与走线（当前为"右区新块 + 网络名短桩"的草稿态，需人工/下一轮美化）；② BQ77915 的 AVDD/VTB/SRP/SRN/PRES 仍待修；③ 预算 V1.3 重算 |
"""
if "执行记录（2026-12-11 已落图）" not in t:
    io.open(p, "w", encoding="utf-8").write(t.rstrip() + add)
    print("P1-REWORK-PLAN updated")

# 2) SELECTION-V2 status
p2 = ROOT + r"\hardware\docs\SELECTION-V2.md"
t2 = io.open(p2, encoding="utf-8").read()
old = "| 充电链路 BQ25792 + CH224Q | ⏳ 待落图 | **已出重画方案 `P1-REWORK-PLAN.md`**（引脚级连接表、新料号、验收步骤）；下一轮执行 |"
new = "| 充电链路 BQ25792 + CH224Q | ✅ **已落图** | P1 已拆除 IP2368 并放入 BQ25792（U11）+ CH224Q（U13）+ 26 件外围；114 网络/0 单脚网/validate 0；DRC 仅 1 条 ATTRMATCHCODE 警告；详见 `P1-REWORK-PLAN.md` §8 |"
if old in t2:
    t2 = t2.replace(old, new)
else:
    t2 = t2.replace("| 充电链路 BQ25792 + CH224Q | ⏳ 待落图 |", "| 充电链路 BQ25792 + CH224Q | ✅ 已落图 |")
io.open(p2, "w", encoding="utf-8").write(t2)
print("SELECTION-V2 status updated")
