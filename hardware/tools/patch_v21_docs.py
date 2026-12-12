import io

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"

def patch(path, pairs, name):
    t = io.open(path, encoding="utf-8").read()
    miss = 0
    for a, b in pairs:
        if a not in t:
            miss += 1
            print("MISS[%s]:" % name, a[:70])
        t = t.replace(a, b)
    io.open(path, "w", encoding="utf-8").write(t)
    print("%s patched, misses=%d" % (name, miss))

# ---------- README ----------
patch(ROOT + r"\README.md", [
    ("- 单波段 VSWR（驻波比）检测与超限停发保护",
     "- 单波段 VSWR（驻波比）检测与超限停发保护\n- **PA 功率 1–5 W 连续可调**：MCU GPIO21 PWM 经 RC 滤波 + 二极管注入 TPS54331 反馈（单板直接连通，仅 J7 一个天线口）"),
    ("| 网络 / 位号 | 123 网络 / 209 位号 | **98 网络 / 161 位号** |",
     "| 网络 / 位号 | 123 网络 / 209 位号 | **100 网络 / 165 位号** |"),
    ("| 天线口 | J7 BNC（3.5）+ J8 SMA（144） | **仅 J7 BNC**；J8/D8/R65 删除 |",
     "| 天线口 | J7 BNC（3.5）+ J8 SMA（144）；PA 输出经 J5 转接 | **仅 J7 BNC**；J5/J8/D8/R65 删除，PA 输出 ANT_3V5 直连 J7 |"),
    ("| 网络 / 位号 | 123 网络 / 209 位号 | **98 网络 / 161 位号** |", "| 网络 / 位号 | 123 网络 / 209 位号 | **100 网络 / 165 位号** |"),
    ("| 单板电子料 | ¥134.01 | **约 ¥120**（详见 `hardware/bom/BUDGET.md`） |",
     "| 单板电子料 | ¥134.01 | **¥97.50**（详见 `hardware/bom/BUDGET.md`） |"),
    ("| BOM 与预算 | [`hardware/bom/`](hardware/bom/)（97→79 行，209→161 位号） |",
     "| BOM 与预算 | [`hardware/bom/`](hardware/bom/)（97→80 行，209→165 位号） |"),
    ("- **6 页原理图 / 98 网络 / 0 单脚网**", "- **6 页原理图 / 100 网络 / 0 单脚网**"),
    ("- DRC：**1 条 `ATTRMATCHCODE` 警告**（9 个新/二供器件的库编号差异，属预期）",
     "- DRC：**1 条 `ATTRMATCHCODE` 警告**（10 个新/二供器件的库编号差异，属预期）"),
    ("- BOM：**79 行 / 161 位号**（原 97 行 / 209 位号）",
     "- BOM：**80 行 / 165 位号**（原 97 行 / 209 位号）\n- 电子料：**¥97.50/板**；单板 ¥718.40；10 片 ¥678.99/板"),
], "README")

# ---------- SPEC ----------
patch(ROOT + r"\hardware\docs\SCHEMATIC-DESIGN-SPEC.md", [
    ("| 版本 | **V2.0 单波段版**（2026-12-12：删除 144 MHz 发射机） |",
     "| 版本 | **V2.1 单波段版**（2026-12-12：删除 144 MHz 发射机 + J5/J7 合并 + PWM 功率控制） |"),
    ("| 状态 | 原理图电气闭环：**98 网络 / 0 单脚网 / DRC 1 条 ATTRMATCHCODE 警告 / 6 页 format validate 0 error**；144 MHz 链路已删除（见 §7） |",
     "| 状态 | 原理图电气闭环：**100 网络 / 0 单脚网 / DRC 1 条 ATTRMATCHCODE 警告 / 6 页 format validate 0 error**；144 MHz 已删除（见 §7） |"),
    ("- **缺口**：`FB_35` 只有 R14/R15 分压（12.56 V），**没有 PWM/DAC 注入**，无法实现 1–5 W 连续功率控制（`RF-CALC.md` §9-①）。需在 R14 下端加 PWM 注入 RC + MCU 引脚（或改用数字电位器）。",
     "- **功率控制（V2.1 已实现，R-07 关闭）**：`FB_35` 由 R14/R15 定 12.56 V；MCU **GPIO21（U3 pad 31/TXD0）**输出 PWM_35 → R77 10 kΩ + C73 1 µF（fc≈16 Hz）→ D9 1N4148W → R79 22 kΩ 注入 FB_35。注入电流 `I=(Vp−0.8−0.6)/22k`，`Vout=12.56−100k·I`：PWM 0%≈12.56 V（≈4 W），PWM 100%≈3.9 V，**6–12.5 V（1–4 W）对应 PWM 约 43–86%**；二极管保证 MCU 未驱动时不影响默认 12.56 V。"),
    ("- BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（**79 行 / 161 位号**，缺 LCSC 0，缺封装 0）。",
     "- BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（**80 行 / 165 位号**，缺 LCSC 0，缺封装 0）。"),
    ("- 核价：`hardware/bom/BOM-COSTED.csv` + `hardware/bom/BUDGET.md`（V2.0）：75/79 行取到立创实时价，**电子料 ¥100.74/板**；单板总成本（5 片打样摊薄 + 10 % 备用金）**≈¥724**；10 片 ≈¥684/板。",
     "- 核价：`hardware/bom/BOM-COSTED.csv` + `hardware/bom/BUDGET.md`（V2.1）：80/80 行取到立创实时价，**电子料 ¥97.50/板**；单板总成本（5 片打样摊薄 + 10 % 备用金）**≈¥718**；10 片 ≈¥679/板。"),
    ("| 网表 | `sch_Netlist.getNetlist('JLCEDA')` | **98 网络 / 0 单脚网** |",
     "| 网表 | `sch_Netlist.getNetlist('JLCEDA')` | **100 网络 / 0 单脚网** |"),
    ("| 关键网 | +3V3 28、+12V 15、GND 153、BAT_B+ 13、BAT_B− 7、I²C 7/7、USB 4/4、MOD_DRV 2、MOD_FB 4、Q7_GATE 4 | ✔ |",
     "| 关键网 | +3V3、+12V、GND 141、BAT_B+ 11、BAT_B− 7、I²C 7/7、TX_FWD 2、TX_REV 2、ANT_3V5 5、PWM_35 2、RC_FILT 4、FB_35 4 | ✔ |"),
    ("| R-07 | 🟠 高 | 3.5 MHz 功率控制缺 PWM/DAC 注入（只有固定 12.56 V） | 在 FB_35 加注入 RC + MCU PWM（或数字电位器） |",
     "| R-07 | ✅ 已修 | 3.5 MHz 功率控制缺 PWM 注入 | V2.1：GPIO21 PWM_35 → R77/C73 → D9 → R79 22 k → FB_35，1–5 W 连续可调 |"),
    ("| **V2.0** | **2026-12-12** | **射频系统简化：删除 144 MHz 发射机（P6 整页）及 J3/J8/D8/R65/U12；保留 3.5 MHz 单波段；98 网络 / 161 位号 / 电子料 ¥100.74** |",
     "| V2.0 | 2026-12-12 | 射频系统简化：删除 144 MHz 发射机（P6 整页）及 J3/J8/D8/R65/U12；保留 3.5 MHz 单波段；98 网络 / 161 位号 / 电子料 ¥100.74 |\n| **V2.1** | **2026-12-12** | **J5/J7 合并（单 BNC 直连）+ TPS54331 FB PWM 注入（GPIO21，1–5 W）；100 网络 / 165 位号 / 电子料 ¥97.50** |"),
], "SPEC")

# ---------- RF-System ----------
patch(ROOT + r"\hardware\docs\RF-System.md", [
    ("   P5_PA_3V5: 匹配网络 + 7 阶 LPF（50 Ω） ─→ [J5] BNC ──(同轴)──→ [J7] BNC ─→ 8 m 垂直拉杆(加感+un-un)",
     "   P5_PA_3V5: 匹配网络 + 7 阶 LPF（50 Ω） ─→ ANT_3V5 ──(单板直连)──→ [J7] BNC ─→ 8 m 垂直拉杆(加感+un-un)"),
    ("> 说明：J5（P5 PA 输出 BNC）与 J7（P7 天线 BNC）之间用 50 Ω 同轴线连接；P7 的取样点在 J7 之前，故 FWD 取 PA 输出、REV 取天线口。",
     "> 说明：V2.1 起 **J5 已删除**，P5 PA 输出网络 `ANT_3V5` 直接与 P7 的 J7 BNC 同名合并（单板直连，无需同轴线）；FWD 取 PA 输出（R64），REV 取天线口（R66）。"),
    ("| 功率控制 | TPS54331 FB 注入 PWM（SS_35/COMP_35/FB_35） | `P ∝ Vdd²`，覆盖 1–5 W（R-07 待固件实现） |",
     "| 功率控制 | **GPIO21 PWM_35 → R77 10k + C73 1µF → D9 1N4148W → R79 22k → FB_35** | `Vout=12.56−100k·I`，12.56 V→3.9 V，**1–5 W 连续可调（R-07 已实现）** |"),
    ("4. **TPS54331 FB 注入**（R-07）：SS_35/COMP_35 需由 MCU PWM + RC 给出，当前仅留网络；",
     "4. ~~TPS54331 FB 注入~~（R-07 已实现）：GPIO21 PWM → R77/C73 → D9 → R79 → FB_35，Layout 时 RC 靠近 FB 引脚；"),
], "RF-System")

# ---------- GPIO-MAP ----------
patch(ROOT + r"\hardware\docs\GPIO-MAP.md", [
    ("| 31 | TXD0 | GPIO21 / U0TXD | `TONE_1K` | ⚠ 与 MCP4725 VOUT 同网，见 §3 |",
     "| 31 | TXD0 | GPIO21 / U0TXD | `PWM_35` | ✔ 复用为 LEDC PWM → TPS54331 FB 功率控制（V2.1；MCP4725/TONE_1K 已删除） |"),
    ("1. **TONE_1K 双驱动**：`TONE_1K` = MCP4725.VOUT + U3.TXD0 + U7.IN+。两个推挽输出并在同一网络：",
     "1. ~~TONE_1K 双驱动~~（V2.1 已解决）：MCP4725 与 TONE_1K 随 144 MHz 链路删除，GPIO21 改作 `PWM_35`（功率控制）。历史记录："),
    ("| 调制音频 | TXD0(GPIO21) 必须高阻；DAC 输出 TONE_1K |",
     "| 功率控制 | GPIO21(PWM_35) 输出 20 kHz PWM，经 RC 滤波后注入 TPS54331 FB |"),
], "GPIO-MAP")
