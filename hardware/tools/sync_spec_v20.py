import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\SCHEMATIC-DESIGN-SPEC.md"
t = io.open(p, encoding="utf-8").read()

repl = [
    # header
    ("| 版本 | V1.0（最终 Layout 前冻结版） |", "| 版本 | **V2.0 单波段版**（2026-12-12：删除 144 MHz 发射机） |"),
    ("| 日期 | 2026-12-11 |", "| 日期 | 2026-12-12 |"),
    ("| 状态 | 原理图电气闭环：**109 网络 / 0 单脚网 / DRC 0 / 7 页 format validate 0 error**（含 F-7 修复后复验）；仍有 16 项手册级问题待修（见 §14） |",
     "| 状态 | 原理图电气闭环：**98 网络 / 0 单脚网 / DRC 1 条 ATTRMATCHCODE 警告 / 6 页 format validate 0 error**；144 MHz 链路已删除（见 §7） |"),
    # §1
    ("单板 ARDF 信标，3S 18650 供电，USB-C PD 充电，BLE 配置，可同时在两个比赛波段发射：",
     "单板 ARDF 信标，3S 18650 供电，USB-C PD 充电，BLE 配置，**单波段 3.5 MHz 发射**（V2.0 起删除 144 MHz）："),
    ("| 80 m | 3.510–3.600 MHz | **A1A**（键控未调制载波） | 传导 **1–5 W** | 垂直 | T2.6 |\n| 2 m | 144.500–144.900 MHz | **A2A**（调幅音频 1 kHz，m = 70–80 %） | **ERP 0.25–1 W** | 水平 | T2.8 |",
     "| 80 m | 3.510–3.600 MHz | **A1A**（键控未调制载波） | 传导 **1–5 W** | 垂直 | T2.6 |\n| ~~2 m~~ | ~~144.500–144.900 MHz~~ | — | — | — | T2.8：**已随 P6 删除，不再实施** |"),
    ("频率稳定度要求 ≤ 50 ppm，两波段共用 25 MHz 晶振（+20 ppm），NTC 温度补偿后剩余 ≤ ±5 ppm。",
     "频率稳定度要求 ≤ 50 ppm，3.5 MHz 链路使用 25 MHz 晶振（+20 ppm），NTC 温度补偿后剩余 ≤ ±5 ppm。"),
    # §2 page table
    ("| P3 | `P3_MCU.esch2` | 主控、时钟、USB、OLED/编码器/蜂鸣器、电池/NTC 采样、MCP4725 DAC | ESP32-C3-MINI-1-N4X（U3）、Si5351A（U4）、Y1/Y2、MCP4725（U12） |",
     "| P3 | `P3_MCU.esch2` | 主控、时钟、USB、OLED/编码器/蜂鸣器、电池/NTC 采样 | ESP32-C3-MINI-1-N4X（U3）、Si5351A（U4）、Y1/Y2（**U12 MCP4725 已删除**） |"),
    ("| P4 | `P4_Synth.esch2` | 频综输出、板间连接 | Si5351A 输出 J3/J4、I²C 上拉 |",
     "| P4 | `P4_Synth.esch2` | 频综输出、板间连接 | Si5351A 输出 J1（CLK1 置 NC）、I²C 上拉 |"),
    ("| P6 | `P6_PA_144.esch2` | 144 MHz 预滤/驱动/末级/调幅/输出滤波 | 2SC3357（Q3/Q4/Q5）、BD139（Q6）、Q7、TLV9301（U7）、LPF |\n", ""),
    ("| P7 | `P7_Antenna.esch2` | 天线端口 + 双波段 VSWR 检测 | J7 BNC（3.5 MHz）、J8 SMA（144 MHz）、BAT54S（D4/D5）、TLV9061（U8/U9） |",
     "| P7 | `P7_Antenna.esch2` | 天线端口 + 单波段 VSWR 检测 | J7 BNC（3.5 MHz）、BAT54S（D4/D5）、TLV9061（U8/U9） |"),
    # §3.1 tree
    ("                     ├─ TPS54331 → +PA35V（3.5 MHz PA 漏极，FB 可调 6–12 V）\n                      └─ L17/L19 → 144 MHz 驱动/末级供电（BD139 串联调幅产生 +PA144）",
     "                     └─ TPS54331 → +PA35V（3.5 MHz PA 漏极，FB 可调 6–12 V）"),
    # §5 Si5351
    ("- **U4 Si5351A**（MSOP-10，I²C **0x60**）：CLK0 3.510–3.600 MHz（3.5 MHz 链路），CLK1 144.500–144.900 MHz（144 MHz 链路）；25 MHz 晶振 Y1（+20 ppm），32.768 kHz Y2 供 RTC。",
     "- **U4 Si5351A**（MSOP-10，I²C **0x60**）：CLK0 3.510–3.600 MHz（3.5 MHz 链路）；CLK1 **关闭（pin 9 NC）**，CLK2 预留；25 MHz 晶振 Y1（+20 ppm），32.768 kHz Y2 供 RTC。"),
    # §7 whole section
    ("## 7. 144 MHz 链路与 A2A 调幅（P6）\n\n```\nCLK_144 → 预滤(L13–L16/C30–C32) → 2SC3357 A 类驱动(Q3) → 二功分 → 2×2SC3357 Class-C(Q4/Q5)\n   → 7 阶 LPF(L8–L11/C39–C41) → OUT_144 → J6 SMA\n                    ▲\n   BD139(Q6)+Q7 串联调幅 ← U7(TLV9301) 反馈环 ← R9/R10/C42 取样 +PA144，TONE_1K 输入\n```\n\n- 输出 LPF：插损 0.69 dB，二次/三次 47.5/75.6 dB，VSWR ≤1.25（`RF-CALC.md` §3）。\n- 调制：`G = 1 + R9/R10 = 1 + 100k/33k = 4.03`（12.1 dB）；m = 0.75 时 DAC 需 1.70 V DC + 1.28 Vpk，**但 Q6 基极需 13.2–14.5 V 摆幅 > 12 V 轨** → 调制裕量不足（`RF-CALC.md` §9-②），需提高 +PA144 供电或降低 R9/R10 增益。\n- **本轮修复 F-6**：R11.2 由 MOD_FB 改接 Q7_GATE，恢复\"U7.OUT → R11 → Q6 基极/Q7 栅极\"的驱动链；MOD_FB = R9/R10/C42/U7.IN− 为纯反馈节点。\n- **F-5**：U7 由 TLV9061（5.5 V）换为 **TLV9301IDBVR（40 V，SOT-23-5，C2867945）**，可安全工作在 +12 V。\n- ERP 核算：载波 0.30 W 时 ERP ≈ 0.204 W < 0.25 W 下限；PEP ≈ 0.63 W。需把载波提到 ≥0.31 W 且滤波损耗 ≤0.5 dB（`RF-CALC.md` §9-③）。",
     "## 7. 144 MHz 链路与 A2A 调幅（P6）——**已删除（V2.0）**\n\n> 2026-12-12 按需求简化射频系统：**整页删除 P6_PA_144**（预滤、2SC3357 驱动/末级、BD139 串联调幅、TLV9301 环路、7 阶 LPF），并同步删除 P4 的 J3/CLK1、P7 的 J8/D8/R65、P3 的 MCP4725（U12）与 TONE_1K 链路。\n>\n> 删除理由：本机仅参加 80 m（3.5 MHz）组别/训练；144 MHz 的 A2A 调幅对 3.5 MHz A1A 无用，删除后 BOM 减少 48 个位号、整页 Layout 面积释放。历史设计数据保留在 `RF-CALC.md` §3/§9、`P6` 相关提交中，仅供参考，不再实施。"),
    # §8 VSWR
    ("- 3.5 MHz：J7 BNC + D7 双向 TVS（SMBJ15A）；144 MHz：J8 SMA + D8 低容 ESD（PESD3V3V1BCSF）。",
     "- 3.5 MHz：J7 BNC + D7 双向 TVS（SMBJ15A）；144 MHz 的 J8 SMA/D8 已随 V2.0 删除。"),
    ("- 共用直接取样检波：`OUT_144/RF_OUT → R63/R64(1 k) → TX_FWD → BAT54S → RC → TLV9061 → ADC_VSWR_FWD`；`ANT_144/ANT_3V5 → R65/R66 → TX_REV → … → ADC_VSWR_REV`。",
     "- 单波段直接取样检波：`RF_OUT → R64(1 k) → TX_FWD → BAT54S → RC → TLV9061 → ADC_VSWR_FWD`；`ANT_3V5 → R66(1 k) → TX_REV → … → ADC_VSWR_REV`。"),
    # §9 antenna
    ("- 144 MHz：**水平半波偶极 996 mm 总长（每臂 498 mm）**，1:1 巴伦；可选正交 turnstile 全向。\n", ""),
    ("- 安装：地钉+4 根对称地网、垂直极化（3.5 MHz）；离地 ≥1 m、水平极化（144 MHz）。",
     "- 安装：地钉+4 根对称地网、垂直极化、离地 ≥1 m（3.5 MHz 单波段）。"),
    # §10 datasheets
    ("- 11 类 IC/晶体管逐脚核对**全部一致**（TPS562201、AMS1117、Si5351A、TPS54331、UCC27517、TLV9301/9061、MCP4725、AO3401A、2SC3357、BD139、IRF510、S8050、BAT54S、B340A、SMBJ15A）；",
     "- 现行器件的逐脚核对见 `DATASHEET-PIN-VERIFY.md` 与 `DATASHEET-VERIFY-V2.md`；**2SC3357 / BD139 / TLV9301 / MCP4725 已不再使用**（UL 手册仅作历史保留）。"),
    # §11 BOM
    ("- BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（97 行 / **209 位号**，缺 LCSC 0，缺封装 0）。",
     "- BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（**79 行 / 161 位号**，缺 LCSC 0，缺封装 0）。"),
    ("- 核价：`hardware/bom/BOM-COSTED.csv` + `hardware/bom/BUDGET.md`：93/97 行取到立创实时价，**电子料 ¥134.01/板**；单板总成本（5 片打样摊薄 + 10 % 备用金）**≈¥772**；10 片 ≈¥728/板（BUDGET V1.1，含 U7 → TLV9301）。",
     "- 核价：`hardware/bom/BOM-COSTED.csv` + `hardware/bom/BUDGET.md`（V2.0）：75/79 行取到立创实时价，**电子料 ¥100.74/板**；单板总成本（5 片打样摊薄 + 10 % 备用金）**≈¥724**；10 片 ≈¥684/板。"),
    # §12 sim
    ("| `dip144.aedt`（0.99 m 偶极，r=2 mm） | ✅ 144.5/144.7/144.9 MHz 三频点全部收敛（<2 min） | ⚠ 同一端口问题（~3 fF 间隙电容），Zin 不可用 |",
     "| `dip144.aedt`（0.99 m 偶极） | 历史模型，**144 MHz 已删除，不再使用** | — |"),
    # §13 acceptance
    ("| 网表 | `sch_Netlist.getNetlist('JLCEDA')` | **109 网络 / 0 单脚网** |",
     "| 网表 | `sch_Netlist.getNetlist('JLCEDA')` | **98 网络 / 0 单脚网** |"),
    ("| 电气规则 | `sch_Drc.check(true,false,true)` | **0 条** |",
     "| 电气规则 | `sch_Drc.check(true,false,true)` | **1 条 `ATTRMATCHCODE` 警告**（9 个新/二供器件库编号差异，属预期） |"),
    ("| 文件格式 | `lceda-pro format validate` ×7 | **全部 0 error / 0 warning** |",
     "| 文件格式 | `lceda-pro format validate` ×6 | **全部 0 error** |"),
    ("| 关键网 | +3V3 28、+12V 15、GND 153、BAT_B+ 13、BAT_B− 7、I²C 7/7、USB 4/4、MOD_DRV 2、MOD_FB 4、Q7_GATE 4 | ✔ |",
     "| 关键网 | +3V3、+12V、GND 141、BAT_B+ 11、BAT_B− 7、I²C 7/7、TX_FWD 2、TX_REV 2、ADC_VSWR_FWD/REV 各 3 | ✔ |"),
    ("| 网络回归 | 修复前后逐脚 diff | 仅 4 处预期差异（R11.2→Q7_GATE；U7 换件重排） |",
     "| 网络回归 | 删除 144 前后逐脚 diff | 仅 CLK_144 / TONE_1K / OUT_144 / ANT_144 等 144 相关网络消失，3.5 MHz 链路无变化 |"),
    # §14 risks
    ("| R-03 | 🟠 高 | TONE_1K 双驱动（MCP4725.VOUT + U3.TXD0） | 串 10 kΩ 或去掉 TXD0 连接；固件置 GPIO21 高阻 |",
     "| R-03 | ✅ 已解决 | TONE_1K 双驱动（MCP4725 + TXD0） | V2.0 删除 MCP4725 与 TONE_1K，U3.TXD0 置 NC |"),
    ("| R-05 | 🟠 高 | 144 MHz A2A 调制裕量不足（需 13.2–14.5 V > 12 V） | 提高 +PA144 供电至 ~15 V 或降低增益 R9/R10 |",
     "| R-05 | ✅ 已删除 | 144 MHz A2A 调制裕量不足 | P6 整页删除，不再适用 |"),
    ("| R-06 | 🟠 高 | 144 MHz 载波 ERP 0.204 W < 0.25 W | 载波 ≥0.31 W + 滤波 ≤0.5 dB + 短馈线 |",
     "| R-06 | ✅ 已删除 | 144 MHz ERP 不足 | P6 整页删除，不再适用 |"),
    ("| R-08 | 🟠 高 | 2×2SC3357 PEP 峰值电流超 Ic,max 1.9–4.9× | 台架验证或加第三只并联 |",
     "| R-08 | ✅ 已删除 | 2×2SC3357 电流超限 | 随 144 MHz 链路删除 |"),
    ("| R-15 | 🟢 低 | P6 重路由后为\"总线+网络名\"混合风格，部分网络靠同名合并 | Layout 前人工复核 P6 可读性 |",
     "| R-15 | ✅ 已删除 | P6 可读性 | 页面已删除 |"),
    # §15 history
    ("| V1.0 | 2026-12-11 | 最终 Layout 前冻结：MCU 换 N4X 后全页复核、修 6 项（F-1…F-6）、补天线/计算/BOM/手册核对文档 |",
     "| V1.0 | 2026-12-11 | 最终 Layout 前冻结：MCU 换 N4X 后全页复核、修 6 项（F-1…F-6）、补天线/计算/BOM/手册核对文档 |\n| **V2.0** | **2026-12-12** | **射频系统简化：删除 144 MHz 发射机（P6 整页）及 J3/J8/D8/R65/U12；保留 3.5 MHz 单波段；98 网络 / 161 位号 / 电子料 ¥100.74** |"),
]
miss = 0
for a, b in repl:
    if a not in t:
        miss += 1
        print("MISS:", a[:80])
    t = t.replace(a, b)
io.open(p, "w", encoding="utf-8").write(t)
print("SPEC V2.0 patched, misses:", miss)
