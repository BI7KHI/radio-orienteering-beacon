import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\SCHEMATIC-DESIGN-SPEC.md"
t = io.open(p, encoding="utf-8").read()
repl = [
    ("- 🔴 **BQ77915 AVDD(pin2)/VTB(pin19) 直连 BAT_B+ 12.6 V（手册绝对最大 3.6 V）**——仍在待修；",
     "- ✅ **BQ77915 支持电路已按手册修正**：AVDD(2) 改为仅 C71 1 µF 到 VSS；VTB(19) 改作 TS 上拉基准（R46 10 k → VTB）；VDD(1) 经 R70 1 k + C72 1 µF（RVDD/CVDD）；LPWR(15) 悬空（NC）；CBO(21) 悬空（NC）；"),
    ("- 🔴 **PACK_NEG（Q10.S）未接 GND**，电池负端到系统地无通路；",
     "- ✅ **PACK_NEG（Q10.S）已接 GND**，电池负端回路打通；"),
    ("- 🟠 BQ77915 侧仍待修：SRP/SRN 反接、PRES 接 GND（HIBERNATE）；",
     "- ✅ BQ77915 侧已修：SRP(10)→BAT_B−（电池侧）、SRN(11)→SENSE（PACK 侧）；PRES(22) 经 R67 10 k 上拉到 BAT_B+（NORMAL 模式）；LD(14) 经 R68 470 k 到 PACK−；OCDP(17) 经 R69 100 k 到 VSS；"),
    ("| R-01 | 🔴 严重 | BQ77915 AVDD/VTB 接 12.6 V（绝对最大 3.6 V） | 串 100 Ω + 3.3 V 齐纳/稳压，或由 +3V3 供电（注意 CBI/CBO 逻辑） |",
     "| R-01 | ✅ 已修 | BQ77915 AVDD/VTB 接 12.6 V | 本轮改为 AVDD 仅电容、VTB 作 TS 基准、VDD 加 RVDD/CVDD |"),
    ("| R-02 | 🔴 严重 | PACK_NEG（Q10.S）未接 GND | 补 GND 连接（电池负端回路） |",
     "| R-02 | ✅ 已修 | PACK_NEG（Q10.S）未接 GND | 本轮 Q10.S 接 GND |"),
    ("| R-04 | ✅ 部分修复 | 充电部分已重画（BQ25792+CH224Q）；BQ77915 的 SRP/SRN、PRES 仍待修 | 按 BQ77915 手册修 SRP/SRN 与 PRES/RHIB |",
     "| R-04 | ✅ 已修复 | IP2368 充电链已换 BQ25792+CH224Q；BQ77915 SRP/SRN/PRES/LD/OCDP 已按手册修正 | — |"),
]
for a, b in repl:
    if a not in t:
        print("MISS:", a[:60])
    t = t.replace(a, b)
io.open(p, "w", encoding="utf-8").write(t)
print("spec updated")

# AUDIT: append round-11 section
p2 = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
t2 = io.open(p2, encoding="utf-8").read()
add = """

---

## 第 11 轮：P1 充电链路重画 + BQ77915 支持电路修正（2026-12-11）

### 11.1 充电链路（IP2368 → BQ25792 + CH224Q）

| 动作 | 说明 |
|---|---|
| 拆除 | U11 IP2368、L1 10 µH、C50、R48、R49–R52（8 件 + 30 段旧线）；J10 D+/D− 标 No-Connect |
| 新增 | BQ25792（U11，C2862876）、CH224Q（U13，C46061833）、L1 1.5 µH（C2849532）、R53 10 mΩ、R54 24 k、R55 100 k、R56 47 k、R57 10 k、R58 100 Ω、R59 10.5 k、C55–C70 |
| 关键默认 | PROG=R59 **10.5 kΩ → POR 3S/12.6 V/1 A**（BQ25792 手册表 9-1/9-2，无需固件即可充电） |
| 结果 | 114 网络（后续 BQ 修正后 **119**）/ 0 单脚网；7 页 validate 0；DRC 仅 1 条 ATTRMATCHCODE 警告 |

### 11.2 BQ77915 支持电路（按 SLUSCU0L 手册逐项）

| 引脚 | 原问题 | 修正 | 复核 |
|---|---|---|---|
| VDD(1) | 直连 BAT_B+ | 加 R70 1 k（RVDD）+ C72 1 µF（CVDD） | VDD_C = U10.1/R70.2/C72.1 |
| AVDD(2) | 直连 12.6 V（绝对最大 3.6 V） | 仅 C71 1 µF 到 VSS | AVDD_C = U10.2/C71.1 |
| VTB(19) | 直连 12.6 V（最大 3.6 V） | 改作 TS 上拉基准：R46 10 k 由 BAT_B+ 改接 VTB | VTB_C = U10.19/R46.2 |
| PRES(22) | 接 GND → HIBERNATE | R67 10 k 上拉到 BAT_B+（NORMAL） | PRES_C = U10.22/R67.2 |
| SRP(10)/SRN(11) | 反接 | SRP→BAT_B−（电池侧）、SRN→SENSE（PACK 侧） | BAT_B− 含 U10.10/R43.2；SENSE 含 U10.11/Q9.2/R43.1 |
| LD(14) | 直连 PACK− | R68 470 k 到 GND（PACK−） | LD_C = U10.14/R68.1 |
| OCDP(17) | 直接接地 | R69 100 k 到 GND（ROCD） | OCDP_C = U10.17/R69.1 |
| LPWR(15) | 接 GND | 单器件应悬空 → No-Connect | DRC CHECKFLOATPIN 清零 |
| CBO(21) | 悬空 | 单器件应悬空 → No-Connect | 同上 |
| PACK_NEG | Q10.2 未接地 | Q10.2 → GND（电池负端回路） | GND 增至 169 脚 |

> 过程中曾把 6 个支持器件排布过密（0603 符号引脚间距 40，器件间距 40 导致引脚重叠短路），已删掉重放为 **x=210 单列、y 间距 60** 的布局并重连。

### 11.3 本轮验收

| 项 | 结果 |
|---|---|
| 网络 | **119 个 / 0 单脚网** |
| DRC | **1 条警告**（ATTRMATCHCODE，9 个新/替换器件与库编号差异） |
| 7 页 validate | **0 error** |
| BOM | 94 行 / **203 位号** |
| 渲染 | `P1_BMS-render-new2.png`（新充电块 + BQ77915 修正可见） |
"""
if "第 11 轮" not in t2:
    io.open(p2, "w", encoding="utf-8").write(t2.rstrip() + add)
    print("AUDIT round-11 appended")

# P1-REWORK-PLAN: append BQ fix record
p3 = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\P1-REWORK-PLAN.md"
t3 = io.open(p3, encoding="utf-8").read()
add3 = """

---

## 9. BQ77915 支持电路修正（同页执行，2026-12-11）

- 依手册 SLUSCU0L 表 7-1/表 9-1/图 9-11 修正：**VDD 加 RVDD(1k)+CVDD(1µF)**、**AVDD 仅 1µF 电容**、**VTB 作 TS 上拉基准**、**PRES 10k 上拉**、**SRP/SRN 换回电池侧/PACK 侧**、**LD 470k**、**OCDP 100k**、**LPWR/CBO 悬空(NC)**、**PACK_NEG(Q10.S) 接 GND**。
- 新增 R67–R70、C71/C72（6 件）；复验 **119 网络 / 0 单脚网 / DRC 仅 1 条 ATTRMATCHCODE / 7 页 validate 0**。
- 教训：0603 符号引脚跨距 40 单位，器件间距必须 ≥60，否则引脚重叠导致网络短路（已重排为 x=210 单列、y 间距 60）。
"""
if "BQ77915 支持电路修正" not in t3:
    io.open(p3, "w", encoding="utf-8").write(t3.rstrip() + add3)
    print("P1-REWORK-PLAN §9 appended")
