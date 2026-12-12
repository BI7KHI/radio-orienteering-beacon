# ARDF 无线电测向信标 — 原理图设计说明书

| 项 | 内容 |
|---|---|
| 工程 | `hardware/eda/ARDF-Beacon-HW`（嘉立创 EDA 专业版 V4.1.126） |
| 版本 | **V2.1 单波段版**（2026-12-12：删除 144 MHz 发射机 + J5/J7 合并 + PWM 功率控制） |
| 日期 | 2026-12-12 |
| 依据 | IARU R1 ARDF Part-B 规则（`assets/documents/_rules_text.txt`）、`DATASHEET-PIN-VERIFY.md`、`RF-CALC.md`、`BUDGET.md` |
| 状态 | 原理图电气闭环：**100 网络 / 0 单脚网 / DRC 1 条 ATTRMATCHCODE 警告 / 6 页 format validate 0 error**；144 MHz 已删除（见 §7） |

---

## 1. 系统概述

单板 ARDF 信标，3S 18650 供电，USB-C PD 充电，BLE 配置，**单波段 3.5 MHz 发射**（V2.0 起删除 144 MHz）：

| 波段 | 频率 | 调制 | 功率 | 极化 | 规则条款 |
|---|---|---|---|---|---|
| 80 m | 3.510–3.600 MHz | **A1A**（键控未调制载波） | 传导 **1–5 W** | 垂直 | T2.6 |
| ~~2 m~~ | ~~144.500–144.900 MHz~~ | — | — | — | T2.8：**已随 P6 删除，不再实施** |

频率稳定度要求 ≤ 50 ppm，3.5 MHz 链路使用 25 MHz 晶振（+20 ppm），NTC 温度补偿后剩余 ≤ ±5 ppm。

## 2. 原理图页面划分

| 页 | 文件 | 内容 | 关键器件 |
|---|---|---|---|
| P1 | `P1_BMS.esch2` | 电池保护 + PD 充电 + 电源开关 | BQ7791500PWR（U10）、**BQ25792（U11）**、**CH224Q（U13）**、Q9/Q10/Q11、J9 电池、J10 USB-C |
| P2 | `P2_Power.esch2` | 12 V 保护、5 V/3.3 V 变换 | F1 PTC 1.5 A、Q1 AO3407A、TPS562201（U1，L20 4.7 µH）、AMS1117-3.3（U2） |
| P3 | `P3_MCU.esch2` | 主控、时钟、USB、OLED/编码器/蜂鸣器、电池/NTC 采样 | ESP32-C3-MINI-1-N4X（U3）、Si5351A（U4）、Y1/Y2（**U12 MCP4725 已删除**） |
| P4 | `P4_Synth.esch2` | 频综输出、板间连接 | Si5351A 输出 J1（CLK1 置 NC）、I²C 上拉 |
| P5 | `P5_PA_3V5.esch2` | 3.5 MHz 激励/功放/输出滤波 + PA 电源调制 | UCC27517（U6）、IRF510（Q8）、TPS552872 Buck-Boost（U21）、7 阶 LPF |
| P6 | `P6_Antenna.esch2` | 3.5 MHz 天线端口（VSWR 测量已删除） | J7 BNC、D7 SMBJ30A |

## 3. 电源与电池管理（P1/P2）

### 3.1 电源树

```
3S 18650 (9.0–12.6 V) ─ J9 ─ BQ77915 保护(Q9/Q10) ─ BAT_B+
   │
   ├─ CH224Q PD 受电（J10 USB-C，请求 12 V）+ BQ25792 升降压充电（5–20 V 输入 → 3S 12.6 V）
   │
   └─ Q11（高边开关, GATE_CTRL/SW3）→ +12V_IN → F1 1.5 A PTC → FUSED_12V
                → D1 SMBJ15A 钳位 + D2 BZT52C10S 栅极钳位
                → Q1 AO3401A 反接保护 → +12V
                     ├─ TPS562201 5.07 V → +5V（USB/显示/逻辑）
                     │      └─ AMS1117-3.3 → +3V3（MCU/频综/DAC/运放）
                     └─ TPS552872 Buck-Boost → +PA35V（3.5 MHz PA 漏极，12.11 V，FB 注入可调约 6.7–12.1 V）
```

### 3.2 关键计算（均已对照手册）

| 项 | 公式 | 结果 | 依据 |
|---|---|---|---|
| 5 V 输出 | `Vout = 0.768 × (1 + R1/R2)` = 0.768×(1+56k/10k) | **5.07 V** | TPS562201 DS §8.2 |
| 3.3 V 输出 | AMS1117-3.3 固定 | 3.30 V | AMS1117 DS |
| PA 电源 | `Vout = 1.2 × (1 + R14/R15)` = 1.2×(1+100k/11k) | **12.11 V**（全电池范围稳压） | TPS552872 DS |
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

- **U3 ESP32-C3-MINI-1-N4X**（4 MB Flash，−40…85 °C，13.2×16.6 mm）：BLE 配置、周期调度、ADC、I²C、USB-Serial-JTAG 烧录。**EN（U3.8）= R89 10 k 上拉到 +3V3 + C82 1 µF 到 GND（τ=10 ms）**，符合模块手册 §9 建议。
- **U4 Si5351A**（MSOP-10，I²C **0x60**）：CLK0 3.510–3.600 MHz（3.5 MHz 链路）；CLK1 **关闭（pin 9 NC）**，CLK2 预留；25 MHz 晶振 Y1（+20 ppm），32.768 kHz Y2 供 RTC。
- I²C 总线：Si5351A(0x60) + **MCP4725(0x61，A0=+3V3)** + SSD1306 OLED(0x3C) + **BQ25792(0x6B)** + J2 扩展；4.7 kΩ 上拉。
- **GPIO 分配、strapping 约束、ADC 通道**:详见 `hardware/docs/GPIO-MAP.md`，要点：
  - ADC1：VBATT=IO0、NTC=IO3；IO1/IO2 已随 VSWR 测量删除设为 NC；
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
   → IRF510 Class-C（漏极 TPS552872 调压）→ 并联谐振 + L 型匹配 → 7 阶 LPF → J5 BNC
```

- 输出 LPF 实测：插损 **0.72/0.76/0.81 dB** @3.51/3.55/3.60 MHz（L_Q=50）；谐波抑制 **49.0 dB @7.02 MHz / 76.7 dB @10.53 MHz**；带内 VSWR ≤1.14（`RF-CALC.md` §1）。
- PA：`Ropt = Vdd²/(2P)`，12 V/4 W → 18 Ω，Idc ≈ 606 mA；6 V → 1 W。
- **功率控制（V2.1 已实现，R-07 关闭）**：`FB_35` 由 R14/R15 定 12.11 V；MCU **GPIO21（U3 pad 31/TXD0）**输出 PWM_35 → R77 10 kΩ + C73 1 µF（fc≈16 Hz）→ D9 1N4148W → R79 22 kΩ 注入 FB_35。注入电流 `I=(Vp−0.8−0.6)/22k`，`Vout=12.11−100k·I`：PWM 0%≈12.11 V（≈4.1 W），PWM 100%≈6.7 V（≈1.2 W）；二极管保证 MCU 未驱动时不影响默认 12.11 V。
- 键控：Q2（GATE_KEY）切断 PA 供电，实现 A1A。

## 7. 144 MHz 链路与 A2A 调幅（P6）——**已删除（V2.0）**

> 2026-12-12 按需求简化射频系统：**整页删除 P6_PA_144**（预滤、2SC3357 驱动/末级、BD139 串联调幅、TLV9301 环路、7 阶 LPF），并同步删除 P4 的 J3/CLK1、P6 的 J8/D8/R65、P3 的 MCP4725（U12）与 TONE_1K 链路。
>
> 删除理由：本机仅参加 80 m（3.5 MHz）组别/训练；144 MHz 的 A2A 调幅对 3.5 MHz A1A 无用，删除后 BOM 减少 48 个位号、整页 Layout 面积释放。历史设计数据保留在 `RF-CALC.md` §3/§9、`P6` 相关提交中，仅供参考，不再实施。

## 8. 天线端口（P6）

- 3.5 MHz：J7 BNC + D7 天线 TVS（SMBJ30A）；144 MHz 的 J8 SMA/D8 已随 V2.0 删除。
- **VSWR 测量电路已按用户决策删除（2026-12-13）**：R64/R66/R87/R88、D4/D5、C37/C50、R61/R62、U8/U9 全部移除；P6 仅保留 J7+D7，`ANT_3V5`=L4.2/J7.5/D7.1。
- U3.5（IO2）/U3.13（IO1）原 ADC_VSWR 输入设为 NC；固件不再做 VSWR 采样/保护，射频功率由 P5 FB 注入开环设定。
- D7 Cj 已按用户要求忽略（保留 SMBJ30A）。

## 9. 天线系统（选型与安装）

详见 **`hardware/docs/ANTENNA-SELECTION.md`**。摘要：

- 3.5 MHz：市售拉杆极限 **5.6 m（ME-56，14 节，M10，¥59）**；底部加感线圈 **49 µH（5.6 m）/ 36.1 µH（8 m）**，1:4 un-un（2:1，12T+12T），抽头调谐；η≈16 %（5.6 m）/32.6 %（8 m）。
- 安装：地钉+4 根对称地网、垂直极化、离地 ≥1 m（3.5 MHz 单波段）。

## 10. 元件与数据手册核对

详见 **`hardware/docs/DATASHEET-PIN-VERIFY.md`**（22 份手册，含 SHA-256/URL）。结论：

- 现行器件的逐脚核对见 `DATASHEET-PIN-VERIFY.md` 与 `DATASHEET-VERIFY-V2.md`；**2SC3357 / BD139 / TLV9301 / MCP4725 已不再使用**（UL 手册仅作历史保留）。
- 共 19 条异常（P-01…P-19），本轮修复 4 条：
  - P-02 TLV9061 供 12 V → 换 TLV9301（F-5）；
  - P-10 ESP32-C3 GND 焊盘孤立 → 加 GND 符号（F-1）；
  - P-14 BOOT_KEY 在 IO8 → 换到 IO9（F-4）；
  - P-19 MCP4725 A0 改 +3V3 → 0x61（F-3，固件需同步）。

## 11. BOM 与预算

- BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（**77 行 / 172 位号**，缺 LCSC 0，缺封装 0；U3/OLED1/BZ1/ENC1 暂为 C99 内部码；HS1 散热器已加入）。
- 核价：`hardware/bom/BUDGET.md`（旧版，待按当前 BOM 重跑 `bom_budget.py`）；当前 BOM 尚未重新取实时价。
- 采购风险（已处理）：IP2368→BQ25792+CH224Q；IRF510→**IRF510PBF（C727603）**；S8050→**S9013（C239009）**；SWPA6045 22 µH/1 µH→**YNR6045-220M（C341068）/ANR6045T1R0N（C7497118）**；TPS54331DRG4→**TPS552872RYQR（C22427496，Buck-Boost）**；PTC→**1210L110/16WR（C720185）**；NTC→**KNTC0603/10KJ3950（C20612968）**。

## 12. 仿真验证（详见 `hardware/docs/ANSYS-SIM.md`）

ANSYS Electronics Desktop 2025 R2 已打通（授权端口 1055 在 Windows 保留段内，改用 10555 本地许可服务；IronPython 2.7 批处理）。

| 模型 | 求解状态 | 结果可信度 |
|---|---|---|
| `whip35.aedt`（8 m 鞭 + 20 m PEC 地 + z=1.30 m 加感片） | ✅ 求解完成（228k→295k 四面体，2 个自适应步收敛，1.83 M 未知量，~30 min） | ⚠ lumped port 与导体未键合（实测呈 ~0.09 pF 串联电容），**Zin/效率/增益不可用** |
| `dip144.aedt`（0.99 m 偶极） | 历史模型，**144 MHz 已删除，不再使用** | — |

**解析/工程校核（可信，脚本 `analytic_check.py` 可复跑）**：
- 3.5 MHz 加感鞭：**纯底部加载谐振 L = 33.55 µH**（与设计文档 33.54 µH 一致）；若线圈上移到馈电点以上 1.0 m（模型中 z=1.30 m）→ 谐振需 **37.9 µH**，1.3 m 处需 **39.5 µH**（即**线圈上移需 +4 µH 量级**）；η：Rcoil=1 Ω → 46.9 %，Q=200 实际线圈 → **34.4 %**（与 RF-CALC 32.6 % 一致）；R_total≈10.3 Ω → 直连 50 Ω VSWR **4.9**，1:4 un-un（匝比 2.20）后 **≈1.2**。
- 144 MHz 偶极：λ/2=1.0359 m，缩短系数 4.1 % → **谐振总长 0.9936 m**（任务 0.99 m 正在谐振点），Zin≈70 Ω，VSWR≈**1.4**，|S11|≈−15 dB；0.95 m 则明显容性失谐（VSWR>3）。
- 结论：**原理图馈电假设在"设计计算"层自洽**，但"仿真已验证"不能给——需按 ANSYS-SIM §7 在 GUI 手工建 integration line 重跑（网格已在工程内）或改同轴+波端口。

## 13. 验收记录（本轮结束状态）

| 检查 | 工具 | 结果 |
|---|---|---|
| 网表 | `sch_Netlist.getNetlist('JLCEDA')` | **100 网络 / 0 单脚网** |
| 电气规则 | `sch_Drc.check(true,false,true)` | **1 条 `ATTRMATCHCODE` 警告**（9 个新/二供器件库编号差异，属预期） |
| 文件格式 | `lceda-pro format validate` ×6 | **全部 0 error** |
| 网络回归 | 删除 144 前后逐脚 diff | 仅 CLK_144 / TONE_1K / OUT_144 / ANT_144 等 144 相关网络消失，3.5 MHz 链路无变化 |
| 关键网 | +3V3、+12V、GND 141、BAT_B+ 11、BAT_B− 7、I²C 7/7、ANT_3V5 5、TX_FWD 2、TX_REV 2、PWM_35 2、RC_FILT 4、INJ_C 2、FB_35 4 | ✔ |

## 14. 风险与待办（Layout 前必须清零）

| 编号 | 级别 | 问题 | 建议动作 |
|---|---|---|---|
| R-01 | ✅ 已修 | BQ77915 AVDD/VTB 接 12.6 V | 本轮改为 AVDD 仅电容、VTB 作 TS 基准、VDD 加 RVDD/CVDD |
| R-02 | ✅ 已修 | PACK_NEG（Q10.S）未接 GND | 本轮 Q10.S 接 GND |
| R-03 | ✅ 已解决 | TONE_1K 双驱动（MCP4725 + TXD0） | V2.0 删除 MCP4725 与 TONE_1K，U3.TXD0 置 NC |
| R-04 | ✅ 已修复 | IP2368 充电链已换 BQ25792+CH224Q；BQ77915 SRP/SRN/PRES/LD/OCDP 已按手册修正 | — |
| R-05 | ✅ 已删除 | 144 MHz A2A 调制裕量不足 | P6 整页删除，不再适用 |
| R-06 | ✅ 已删除 | 144 MHz ERP 不足 | P6 整页删除，不再适用 |
| R-07 | ✅ 已修 | 3.5 MHz 功率控制缺 PWM 注入 | V2.1：GPIO21 PWM_35 → R77/C73 → D9 → R79 22 k → FB_35，1–5 W 连续可调 |
| R-08 | ✅ 已删除 | 2×2SC3357 电流超限 | 随 144 MHz 链路删除 |
| R-09 | ✅ 已修 | D3 B5819W 阴阳极反接（+5V→USB 导通） | 本轮 F-7：镜像后 A→VBUS、K→+5V |
| R-10 | ✅ 已解决 | IP2368/IRF510/S8050/部分电感停售 | 替代料已选定并落 BOM（见 §11 与 `SELECTION-V2.md`） |
| R-11 | ✅ 已解决 | ESP32 EN 原直接接 +3V3（无 RC） | 已补 R89 10 k + C82 1 µF（EN_RC），τ=10 ms |
| R-12 | ✅ 已删除 | ADC 极端驻波时超 3.1 V 推荐量程 | VSWR 测量已删除，不再适用 |
| R-13 | ✅ 已解决 | 3.5 MHz LPF 电容 C13/C28 已换 C0G（C97876）；C26 改 200 pF C0G | 见第 26/27 轮审计与 `PRE-LAYOUT-FINAL-CHECK.md` |
| R-14 | 🟡 中 | HFSS 两模型已求解，但 lumped port 未与导体键合（AEDT 2025 R2 批处理限制）→ Zin/效率/增益不可信 | GUI 手工画 integration line 重跑（网格已存），或改同轴馈电+波端口 |
| R-15 | ✅ 已删除 | P6 可读性 | 页面已删除 |
| R-16 | 🟢 低 | P3 页面文字注释仍为旧版（Micro-USB、旧分压值） | 更新页面文字 |

## 15. 版本历史

| 版本 | 日期 | 变更 |
|---|---|---|
| V1.0 | 2026-12-11 | 最终 Layout 前冻结：MCU 换 N4X 后全页复核、修 6 项（F-1…F-6）、补天线/计算/BOM/手册核对文档 |
| V2.0 | 2026-12-12 | 射频系统简化：删除 144 MHz 发射机（P6 整页）及 J3/J8/D8/R65/U12；保留 3.5 MHz 单波段；98 网络 / 161 位号 / 电子料 ¥100.74 |
| **V2.2** | **2026-12-12** | **J5/J7 合并 + TPS552872 Buck-Boost 12.1 V + Q14 NPN 键控；107 网络 / 176 位号 / 电子料待重算** |
| **V2.3** | **2026-12-12** | **非阻塞项落地（C0G/200 pF/4.7 µH/1.5 A PTC/续流管/4.7 pF/IO2 上拉）+ 器件标准化复验；107 网络 / 0 单脚网 / DRC 0 / BOM 76 行 181 位号；R64/R66 修正为 10 k** |
| **V2.4** | **2026-12-13** | **删除 VSWR 测量（P6 仅 J7+D7，U3.5/13 NC）；新增 HS1 FA-T220-25E 散热器；101 网络 / 0 单脚网 / DRC 0 / BOM 75 行 169 位号** |
| **V2.5** | **2026-12-13** | **ESP32 EN 审计：补 R89 10 k+C82 1 µF（EN_RC，τ=10 ms）；102 网络 / 0 单脚网 / DRC 0 / BOM 77 行 172 位号** |
