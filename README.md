# RADIO-ORIENTEERING-BEACON

> 一种用于无线电定向运动的信标设备，用于低成本 ARDF（无线电定向）比赛和训练。
> **V2.0 单波段版（2026-12-12）**：射频系统简化为**仅 3.5 MHz 发射机**，删除原 144 MHz 发射链路。

## 功能特点

- **3.5 MHz（80 m 波段）单频发射**：3.510–3.600 MHz，步进 10 kHz，A1A 键控未调制载波
- 手机 APP / BLE 参数调整
- 支持多种发射模式（连续发射、间歇发射等）
- 低功耗设计，适合长时间使用
- 机载 OLED 显示屏，支持离线配置
- 单波段 VSWR（驻波比）检测与超限停发保护
- **PA 功率 1–5 W 连续可调**：MCU GPIO21 PWM 经 RC 滤波 + 二极管注入 TPS54331 反馈（单板直接连通，仅 J7 一个天线口）

## 硬件选型

- 主控选用 **ESP32-C3-MINI-1-N4X**，支持 BLE 配置
- **射频（单波段）**：Si5351A 合成 3.5 MHz → 7 阶 LPF → UCC27517 驱动 → **IRF510 Class-C PA**（TPS54331 调压，1–5 W）→ 7 阶 LPF → BNC
- **天线**：8 m 垂直拉杆 + 底部加感 + 1:4 un-un（水平/双频正交偶极方案已随 144 MHz 删除）
- **电源**：3S 18650 + BQ77915 保护 + BQ25792 升降压充电（USB-C PD，CH224Q 受电）

完整选型见 [`hardware/docs/SELECTION-V2.md`](hardware/docs/SELECTION-V2.md)；
原始双波段方案保存在 [`assets/documents/Hardware-Solution.md`](assets/documents/Hardware-Solution.md)（**V1 历史版本，144 MHz 部分已不实施**）。

## 射频系统简化说明（V2.0）

| 项目 | V1（双波段） | V2（单波段） |
|---|---|---|
| 原理图页数 | 7 页 | **6 页**（删除 `P6_PA_144`） |
| 3.5 MHz 链路 | P4 → P5 → P7 | **保留**（P4 → P5 → P7） |
| 144 MHz 链路 | P4 CLK1 → J3 → P6（2SC3357×3 + BD139 调幅）→ J6 | **整页删除**；CLK1 置 NC |
| A2A 调幅 | MCP4725 DAC + TLV9061 环路（P3/P6） | **删除**（A1A 无需调制） |
| 天线口 | J7 BNC（3.5）+ J8 SMA（144）；PA 输出经 J5 转接 | **仅 J7 BNC**；J5/J8/D8/R65 删除，PA 输出 ANT_3V5 直连 J7 |
| 网络 / 位号 | 123 网络 / 209 位号 | **102 网络 / 170 位号** |
| 单板电子料 | ¥134.01 | **¥98.48**（详见 `hardware/bom/BUDGET.md`） |

## 文档与工具

| 内容 | 位置 |
|---|---|
| 射频系统方案（单波段 V2.0） | [`hardware/docs/RF-System.md`](hardware/docs/RF-System.md) |
| 原理图设计说明书（总） | [`hardware/docs/SCHEMATIC-DESIGN-SPEC.md`](hardware/docs/SCHEMATIC-DESIGN-SPEC.md) |
| 选型决策与改料记录 | [`hardware/docs/SELECTION-V2.md`](hardware/docs/SELECTION-V2.md) |
| 数据手册逐脚核对（V2 复核） | [`hardware/docs/DATASHEET-VERIFY-V2.md`](hardware/docs/DATASHEET-VERIFY-V2.md) |
| 各轮复核与 DRC 闭环 | [`hardware/docs/AUDIT.md`](hardware/docs/AUDIT.md) |
| BOM 与预算 | [`hardware/bom/`](hardware/bom/)（97→80 行，209→170 位号） |
| 器件技术手册 | [`assets/datasheet/`](assets/datasheet/)（27 份 + manifest） |
| 可复算计算书 | [`tools/rfcalc.py`](tools/rfcalc.py)、[`hardware/docs/RF-CALC.md`](hardware/docs/RF-CALC.md)（144 MHz 章节为历史保留） |
| 硬件选型专家 Skill（源） | [`skills/hardware-selection/`](skills/hardware-selection/)（已安装到 `~/.dsh/skills/`） |

## 电路设计特性

> 使用嘉立创 EDA 专业版（LCEDA Pro 4.1.126）进行原理图设计；Agent 通过 CLI/CDP 驱动编辑器执行设计、校验与导出。
> 项目包含针对本项目的设计 Skill，由本人总结。

## V2.0 验收状态（2026-12-12）

- **6 页原理图 / 102 网络 / 0 单脚网**
- DRC：**1 条 `ATTRMATCHCODE` 警告**（10 个新/二供器件的库编号差异，属预期）
- 6 页 `format validate`：**0 error**
- BOM：**80 行 / 170 位号**（原 97 行 / 209 位号）
- 电子料：**¥98.48/板**；单板 ¥719.50；10 片 ¥680.09/板
- 电池保护 FET：**DMN3051L-7（C155348，30 V / Vgs ±20 V / 5.8 A / 38 mΩ）**，AO3400A 已因 Vgs ±12 V 裕量不足被替换
- 渲染检查图：`hardware/docs/P4_Synth-render-simplified.png`、`P7_Antenna-render-simplified.png`、`P3_MCU-render-simplified.png`
