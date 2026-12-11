# ARDF 无线电测向信标 — 原理图设计说明书

| 项 | 内容 |
|---|---|
| 工程 | `hardware/eda/ARDF-Beacon-HW`（嘉立创 EDA 专业版 V4.1.126） |
| 版本 | V1.0（最终 Layout 前冻结版） |
| 日期 | 2026-12-11 |
| 依据 | IARU R1 ARDF Part-B 规则（`assets/documents/_rules_text.txt`）、`DATASHEET-PIN-VERIFY.md`、`RF-CALC.md`、`BUDGET.md` |
| 状态 | 原理图电气闭环：**109 网络 / 0 单脚网 / DRC 0 / 7 页 format validate 0 error**（含 F-7 修复后复验）；仍有 16 项手册级问题待修（见 §14） |

---

## 1. 系统概述

单板 ARDF 信标，3S 18650 供电，USB-C PD 充电，BLE 配置，可同时在两个比赛波段发射：

| 波段 | 频率 | 调制 | 功率 | 极化 | 规则条款 |
|---|---|---|---|---|---|
| 80 m | 3.510–3.600 MHz | **A1A**（键控未调制载波） | 传导 **1–5 W** | 垂直 | T2.6 |
| 2 m | 144.500–144.900 MHz | **A2A**（调幅音频 1 kHz，m = 70–80 %） | **ERP 0.25–1 W** | 水平 | T2.8 |

频率稳定度要求 ≤ 50 ppm，两波段共用 25 MHz 晶振（+20 ppm），NTC 温度补偿后剩余 ≤ ±5 ppm。

## 2. 原理图页面划分

| 页 | 文件 | 内容 | 关键器件 |
|---|---|---|---|
| P1 | `P1_BMS.esch2` | 电池保护 + PD 充电 + 电源开关 | BQ7791500PWR（U10）、**BQ25792（U11）**、**CH224Q（U13）**、Q9/Q10/Q11、J9 电池、J10 USB-C |
| P2 | `P2_Power.esch2` | 12 V 保护、5 V/3.3 V 变换 | F1 PTC、Q1 AO3401A、TPS562201（U1）、AMS1117-3.3（U2） |
| P3 | `P3_MCU.esch2` | 主控、时钟、USB、OLED/编码器/蜂鸣器、电池/NTC 采样、MCP4725 DAC | ESP32-C3-MINI-1-N4X（U3）、Si5351A（U4）、Y1/Y2、MCP4725（U12） |
| P4 | `P4_Synth.esch2` | 频综输出、板间连接 | Si5351A 输出 J3/J4、I²C 上拉 |
| P5 | `P5_PA_3V5.esch2` | 3.5 MHz 激励/功放/输出滤波 + PA 电源调制 | UCC27517（U6）、IRF510（Q8）、TPS54331（U5）、7 阶 LPF |
| P6 | `P6_PA_144.esch2` | 144 MHz 预滤/驱动/末级/调幅/输出滤波 | 2SC3357（Q3/Q4/Q5）、BD139（Q6）、Q7、TLV9301（U7）、LPF |
| P7 | `P7_Antenna.esch2` | 天线端口 + 双波段 VSWR 检测 | J7 BNC（3.5 MHz）、J8 SMA（144 MHz）、BAT54S（D4/D5）、TLV9061（U8/U9） |

## 3. 电源与电池管理（P1/P2）

### 3.1 电源树

```
3S 18650 (9.0–12.6 V) ─ J9 ─ BQ77915 保护(Q9/Q10) ─ BAT_B+
   │
   ├─ CH224Q PD 受电（J10 USB-C，请求 12 V）+ BQ25792 升降压充电（5–20 V 输入 → 3S 12.6 V）
   │
   └─ Q11（高边开关, GATE_CTRL/SW3）→ +12V_IN → F1 1.1 A PTC → FUSED_12V
                → D1 SMBJ15A 钳位 + D2 BZT52C10S 栅极钳位
                → Q1 AO3401A 反接保护 → +12V
                     ├─ TPS562201 5.07 V → +5V（USB/显示/逻辑）
                     │      └─ AMS1117-3.3 → +3V3（MCU/频综/DAC/运放）
                     ├─ TPS54331 → +PA35V（3.5 MHz PA 漏极，FB 可调 6–12 V）
                     └─ L17/L19 → 144 MHz 驱动/末级供电（BD139 串联调幅产生 +PA144）
```

### 3.2 关键计算（均已对照手册）

| 项 | 公式 | 结果 | 依据 |
|---|---|---|---|
| 5 V 输出 | `Vout = 0.768 × (1 + R1/R2)` = 0.768×(1+56k/10k) | **5.07 V** | TPS562201 DS §8.2 |
| 3.3 V 输出 | AMS1117-3.3 固定 | 3.30 V | AMS1117 DS |
| PA 电源 | `Vout = 0.8 × (1 + R14/R15)` = 0.8×(1+100k/6.8k) | **12.56 V** | TPS54331 DS |
| 电池采样 | `Vadc = Vbat × R22/(R21+R22)` = 12.6×30k/130k | **2.91 V**（ADC 11 dB 量程 ~3.1 V，余量 6 %） | ESP32-C3 DS |
| NTC 采样 | 10 kΩ B3950 + 10 kΩ 上拉 | 0/25/45 °C → 2.41/1.65/1.09 V | — |
| 充电 | **BQ25792**：PROG 电阻 R59 = 10.5 kΩ → POR 默认 **3S / VREG 12.6 V / ICHG 1 A**（上下电即充，不依赖固件）；ILIM_HIZ 分压 → 输入 3 A；I²C 0x6B 可改写 ICHG/状态 | 12.6 V，默认 1 A（可软件提到 2 A） | BQ25792 表 9-1/9-2 |

### 3.3 本页已知问题（详见 §14）

- ✅ **BQ77915 支持电路已按手册修正**：AVDD(2) 改为仅 C71 1 µF 到 VSS；VTB(19) 改作 TS 上拉基准（R46 10 k → VTB）；VDD(1) 经 R70 1 k + C72 1 µF（RVDD/CVDD）；LPWR(15) 悬空（NC）；CBO(21) 悬空（NC）；
- ✅ **PACK_NEG（Q10.S）已接 GND**，电池负端回路打通；
- ✅ **充电链路已重画**（2026-12-11）：IP2368（停售）→ **BQ25792 + CH224Q**，原 VBUSG/H 桥/LX 等缺陷随器件移除（见 `P1-REWORK-PLAN.md` §8 执行记录）；
- ✅ BQ77915 侧已修：SRP(10)→BAT_B−（电池侧）、SRN(11)→SENSE（PACK 侧）；PRES(22) 经 R67 10 k 上拉到 BAT_B+（NORMAL 模式）；LD(14) 经 R68 470 k 到 PACK−；OCDP(17) 经 R69 100 k 到 VSS；
- ✅ **IP2368（C5203723）停售**已解决：改用 BQ25792（C2862876，库存 5609）+ CH224Q（C46061833，库存 12018），见 `SELECTION-V2.md`。

## 4. 主控与时钟（P3/P4）

- **U3 ESP32-C3-MINI-1-N4X**（4 MB Flash，−40…85 °C，13.2×16.6 mm）：BLE 配置、周期调度、ADC、I²C、USB-Serial-JTAG 烧录。
- **U4 Si5351A**（MSOP-10，I²C **0x60**）：CLK0 3.510–3.600 MHz（3.5 MHz 链路），CLK1 144.500–144.900 MHz（144 MHz 链路）；25 MHz 晶振 Y1（+20 ppm），32.768 kHz Y2 供 RTC。
- I²C 总线：Si5351A(0x60) + **MCP4725(0x61，A0=+3V3)** + SSD1306 OLED(0x3C) + **BQ25792(0x6B)** + J2 扩展；4.7 kΩ 上拉。
- **GPIO 分配、strapping 约束、ADC 通道**:详见 `hardware/docs/GPIO-MAP.md`，要点：
  - ADC1：VBATT=IO0、VSWR_FWD=IO1、VSWR_REV=IO2、NTC=IO3；
  - **BOOT_KEY 必须放 GPIO9**（strapping，本轮已从 IO8 换到 IO9），ENC_A 移至 IO8；
  - USB D−/D+ = IO18/IO19（固定功能）；
  - `TONE_1K` 同时接 MCP4725.VOUT 与 U3.TXD0 → 固件必须把 GPIO21 置高阻（见 §14 R-03）。

## 5. 人机界面

| 功能 | 器件 | 连接 |
|---|---|---|
| 旋转编码器 | EC1106S（C9900001788） | A=IO8、B=IO7、SW=IO10，10 kΩ 上拉 + 100 nF 消抖 |
| 用户键/BOOT 键 | 6×6 轻触 ×2 | USER_KEY=IO20(RXD0)、BOOT_KEY=IO9 |
| 蜂鸣器 | 有源蜂鸣器 3 V + S8050 | IO6 → 1 kΩ → S8050 → BZ1 |
| OLED | 0.96″ SSD1306 4P（C9900004566） | I²C + J2 |
| 烧录/供电 | USB-C 16P（USB1）+ 22 Ω + 5.1 kΩ CC | IO18/IO19；VBUS 经 B5819W 到 +5V（**不得接 +3V3**） |

## 6. 3.5 MHz 发射链路（P5）

```
Si5351 CLK0 → J4 → 7 阶 LPF(L6/L12/L3/L7/L4 + C13/C14/C28/C29) → UCC27517(0/12 V 栅驱动)
   → IRF510 Class-C（漏极 TPS54331 调压）→ 并联谐振 + L 型匹配 → 7 阶 LPF → J5 BNC
```

- 输出 LPF 实测：插损 **0.72/0.76/0.81 dB** @3.51/3.55/3.60 MHz（L_Q=50）；谐波抑制 **49.0 dB @7.02 MHz / 76.7 dB @10.53 MHz**；带内 VSWR ≤1.14（`RF-CALC.md` §1）。
- PA：`Ropt = Vdd²/(2P)`，12 V/4 W → 18 Ω，Idc ≈ 606 mA；6 V → 1 W。
- **缺口**：`FB_35` 只有 R14/R15 分压（12.56 V），**没有 PWM/DAC 注入**，无法实现 1–5 W 连续功率控制（`RF-CALC.md` §9-①）。需在 R14 下端加 PWM 注入 RC + MCU 引脚（或改用数字电位器）。
- 键控：Q2（GATE_KEY）切断 PA 供电，实现 A1A。

## 7. 144 MHz 链路与 A2A 调幅（P6）

```
CLK_144 → 预滤(L13–L16/C30–C32) → 2SC3357 A 类驱动(Q3) → 二功分 → 2×2SC3357 Class-C(Q4/Q5)
   → 7 阶 LPF(L8–L11/C39–C41) → OUT_144 → J6 SMA
                    ▲
   BD139(Q6)+Q7 串联调幅 ← U7(TLV9301) 反馈环 ← R9/R10/C42 取样 +PA144，TONE_1K 输入
```

- 输出 LPF：插损 0.69 dB，二次/三次 47.5/75.6 dB，VSWR ≤1.25（`RF-CALC.md` §3）。
- 调制：`G = 1 + R9/R10 = 1 + 100k/33k = 4.03`（12.1 dB）；m = 0.75 时 DAC 需 1.70 V DC + 1.28 Vpk，**但 Q6 基极需 13.2–14.5 V 摆幅 > 12 V 轨** → 调制裕量不足（`RF-CALC.md` §9-②），需提高 +PA144 供电或降低 R9/R10 增益。
- **本轮修复 F-6**：R11.2 由 MOD_FB 改接 Q7_GATE，恢复"U7.OUT → R11 → Q6 基极/Q7 栅极"的驱动链；MOD_FB = R9/R10/C42/U7.IN− 为纯反馈节点。
- **F-5**：U7 由 TLV9061（5.5 V）换为 **TLV9301IDBVR（40 V，SOT-23-5，C2867945）**，可安全工作在 +12 V。
- ERP 核算：载波 0.30 W 时 ERP ≈ 0.204 W < 0.25 W 下限；PEP ≈ 0.63 W。需把载波提到 ≥0.31 W 且滤波损耗 ≤0.5 dB（`RF-CALC.md` §9-③）。

## 8. 天线端口与 VSWR 检测（P7）

- 3.5 MHz：J7 BNC + D7 双向 TVS（SMBJ15A）；144 MHz：J8 SMA + D8 低容 ESD（PESD3V3V1BCSF）。
- 共用直接取样检波：`OUT_144/RF_OUT → R63/R64(1 k) → TX_FWD → BAT54S → RC → TLV9061 → ADC_VSWR_FWD`；`ANT_144/ANT_3V5 → R65/R66 → TX_REV → … → ADC_VSWR_REV`。
- 判据：`ρ = √(Pre_v/Pre_f)`，`VSWR = (1+ρ)/(1−ρ)`；>2 告警、>3 持续 200 ms 停发。
- 局限：直接取样方向性有限，Layout 后需实测 FWD/REV 分离度；如不足改定向耦合器（P7 备注已注明 `-20 dB / 直向性 ≥20 dB` 的微带耦合器方案）。

## 9. 天线系统（选型与安装）

详见 **`hardware/docs/ANTENNA-SELECTION.md`**。摘要：

- 3.5 MHz：市售拉杆极限 **5.6 m（ME-56，14 节，M10，¥59）**；底部加感线圈 **49 µH（5.6 m）/ 36.1 µH（8 m）**，1:4 un-un（2:1，12T+12T），抽头调谐；η≈16 %（5.6 m）/32.6 %（8 m）。
- 144 MHz：**水平半波偶极 996 mm 总长（每臂 498 mm）**，1:1 巴伦；可选正交 turnstile 全向。
- 安装：地钉+4 根对称地网、垂直极化（3.5 MHz）；离地 ≥1 m、水平极化（144 MHz）。

## 10. 元件与数据手册核对

详见 **`hardware/docs/DATASHEET-PIN-VERIFY.md`**（22 份手册，含 SHA-256/URL）。结论：

- 11 类 IC/晶体管逐脚核对**全部一致**（TPS562201、AMS1117、Si5351A、TPS54331、UCC27517、TLV9301/9061、MCP4725、AO3401A、2SC3357、BD139、IRF510、S8050、BAT54S、B340A、SMBJ15A）；
- 共 19 条异常（P-01…P-19），本轮修复 4 条：
  - P-02 TLV9061 供 12 V → 换 TLV9301（F-5）；
  - P-10 ESP32-C3 GND 焊盘孤立 → 加 GND 符号（F-1）；
  - P-14 BOOT_KEY 在 IO8 → 换到 IO9（F-4）；
  - P-19 MCP4725 A0 改 +3V3 → 0x61（F-3，固件需同步）。

## 11. BOM 与预算

- BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（84 行 / **179 位号**，缺 LCSC 0，缺封装 0）。
- 核价：`hardware/bom/BOM-COSTED.csv` + `hardware/bom/BUDGET.md`：72/84 行取到立创实时价，**电子料 ¥132.52/板**；单板总成本（5 片打样摊薄 + 10 % 备用金）**≈¥760**；10 片 ≈¥720/板（BUDGET V1.1，含 U7 → TLV9301）。
- 采购风险（已处理）：IP2368→BQ25792+CH224Q；IRF510→**IRF510PBF（C727603）**；S8050→**S9013（C239009）**；SWPA6045 22 µH/1 µH→**YNR6045-220M（C341068）/ANR6045T1R0N（C7497118）**；TPS54331DRG4→**TPS54331DR（C9865）**；PTC→**1210L110/16WR（C720185）**；NTC→**KNTC0603/10KJ3950（C20612968）**。

## 12. 仿真验证（详见 `hardware/docs/ANSYS-SIM.md`）

ANSYS Electronics Desktop 2025 R2 已打通（授权端口 1055 在 Windows 保留段内，改用 10555 本地许可服务；IronPython 2.7 批处理）。

| 模型 | 求解状态 | 结果可信度 |
|---|---|---|
| `whip35.aedt`（8 m 鞭 + 20 m PEC 地 + z=1.30 m 加感片） | ✅ 求解完成（228k→295k 四面体，2 个自适应步收敛，1.83 M 未知量，~30 min） | ⚠ lumped port 与导体未键合（实测呈 ~0.09 pF 串联电容），**Zin/效率/增益不可用** |
| `dip144.aedt`（0.99 m 偶极，r=2 mm） | ✅ 144.5/144.7/144.9 MHz 三频点全部收敛（<2 min） | ⚠ 同一端口问题（~3 fF 间隙电容），Zin 不可用 |

**解析/工程校核（可信，脚本 `analytic_check.py` 可复跑）**：
- 3.5 MHz 加感鞭：**纯底部加载谐振 L = 33.55 µH**（与设计文档 33.54 µH 一致）；若线圈上移到馈电点以上 1.0 m（模型中 z=1.30 m）→ 谐振需 **37.9 µH**，1.3 m 处需 **39.5 µH**（即**线圈上移需 +4 µH 量级**）；η：Rcoil=1 Ω → 46.9 %，Q=200 实际线圈 → **34.4 %**（与 RF-CALC 32.6 % 一致）；R_total≈10.3 Ω → 直连 50 Ω VSWR **4.9**，1:4 un-un（匝比 2.20）后 **≈1.2**。
- 144 MHz 偶极：λ/2=1.0359 m，缩短系数 4.1 % → **谐振总长 0.9936 m**（任务 0.99 m 正在谐振点），Zin≈70 Ω，VSWR≈**1.4**，|S11|≈−15 dB；0.95 m 则明显容性失谐（VSWR>3）。
- 结论：**原理图馈电假设在"设计计算"层自洽**，但"仿真已验证"不能给——需按 ANSYS-SIM §7 在 GUI 手工建 integration line 重跑（网格已在工程内）或改同轴+波端口。

## 13. 验收记录（本轮结束状态）

| 检查 | 工具 | 结果 |
|---|---|---|
| 网表 | `sch_Netlist.getNetlist('JLCEDA')` | **109 网络 / 0 单脚网** |
| 电气规则 | `sch_Drc.check(true,false,true)` | **0 条** |
| 文件格式 | `lceda-pro format validate` ×7 | **全部 0 error / 0 warning** |
| 网络回归 | 修复前后逐脚 diff | 仅 4 处预期差异（R11.2→Q7_GATE；U7 换件重排） |
| 关键网 | +3V3 28、+12V 15、GND 153、BAT_B+ 13、BAT_B− 7、I²C 7/7、USB 4/4、MOD_DRV 2、MOD_FB 4、Q7_GATE 4 | ✔ |

## 14. 风险与待办（Layout 前必须清零）

| 编号 | 级别 | 问题 | 建议动作 |
|---|---|---|---|
| R-01 | ✅ 已修 | BQ77915 AVDD/VTB 接 12.6 V | 本轮改为 AVDD 仅电容、VTB 作 TS 基准、VDD 加 RVDD/CVDD |
| R-02 | ✅ 已修 | PACK_NEG（Q10.S）未接 GND | 本轮 Q10.S 接 GND |
| R-03 | 🟠 高 | TONE_1K 双驱动（MCP4725.VOUT + U3.TXD0） | 串 10 kΩ 或去掉 TXD0 连接；固件置 GPIO21 高阻 |
| R-04 | ✅ 已修复 | IP2368 充电链已换 BQ25792+CH224Q；BQ77915 SRP/SRN/PRES/LD/OCDP 已按手册修正 | — |
| R-05 | 🟠 高 | 144 MHz A2A 调制裕量不足（需 13.2–14.5 V > 12 V） | 提高 +PA144 供电至 ~15 V 或降低增益 R9/R10 |
| R-06 | 🟠 高 | 144 MHz 载波 ERP 0.204 W < 0.25 W | 载波 ≥0.31 W + 滤波 ≤0.5 dB + 短馈线 |
| R-07 | 🟠 高 | 3.5 MHz 功率控制缺 PWM/DAC 注入（只有固定 12.56 V） | 在 FB_35 加注入 RC + MCU PWM（或数字电位器） |
| R-08 | 🟠 高 | 2×2SC3357 PEP 峰值电流超 Ic,max 1.9–4.9× | 台架验证或加第三只并联 |
| R-09 | ✅ 已修 | D3 B5819W 阴阳极反接（+5V→USB 导通） | 本轮 F-7：镜像后 A→VBUS、K→+5V |
| R-10 | ✅ 已解决 | IP2368/IRF510/S8050/部分电感停售 | 替代料已选定并落 BOM（见 §11 与 `SELECTION-V2.md`） |
| R-11 | 🟡 中 | EN 直接接 +3V3（无 RC） | 加 10 kΩ + 1 µF |
| R-12 | 🟡 中 | ADC 极端驻波时超 3.1 V 推荐量程（未超绝对最大） | 固件按 3.1 V 饱和；或加钳位 |
| R-13 | 🟡 中 | 3.5 MHz LPF 电容 C13/C28 为 X7R | 改 C0G，指定电感 Q≥100 |
| R-14 | 🟡 中 | HFSS 两模型已求解，但 lumped port 未与导体键合（AEDT 2025 R2 批处理限制）→ Zin/效率/增益不可信 | GUI 手工画 integration line 重跑（网格已存），或改同轴馈电+波端口 |
| R-15 | 🟢 低 | P6 重路由后为"总线+网络名"混合风格，部分网络靠同名合并 | Layout 前人工复核 P6 可读性 |
| R-16 | 🟢 低 | P3 页面文字注释仍为旧版（Micro-USB、旧分压值） | 更新页面文字 |

## 15. 版本历史

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0 | 2026-12-11 | 最终 Layout 前冻结：MCU 换 N4X 后全页复核、修 6 项（F-1…F-6）、补天线/计算/BOM/手册核对文档 |
