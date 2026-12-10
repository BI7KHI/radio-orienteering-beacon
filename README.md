# RADIO-ORIENTEERING-BEACON

> 一种用于无线电定向运动的信标设备，用于低成本ARDF（无线电定向）比赛和训练。该设备能够发射特定频率的无线电信号，供参赛者使用接收器进行定位和导航。

## 功能特点

- 3.5Mhz/144Mhz频率发射可选
- 手机APP参数调整
- 支持多种发射模式（连续发射、间歇发射等）
- 低功耗设计，适合长时间使用
- 机载OLED显示屏，支持离线配置

## 硬件选型

- 主控选用**ESP32C3**,支持蓝牙配置功能

完整选型见 [`assets/documents/Hardware-Solution.md`](assets/documents/Hardware-Solution.md)：
- Si5351A 单芯片双频合成、IRF510 3.5 MHz 功放、2×2SC3357 144 MHz 功放、正交偶极与 8 m 垂直天线。

## 文档与工具

| 内容 | 位置 |
|---|---|
| 硬件方案与选型说明 | [`assets/documents/Hardware-Solution.md`](assets/documents/Hardware-Solution.md) |
| 赛事规则依据（Part B） | `assets/documents/RULES ... PART-B.pdf` |
| 器件技术手册（13 份 + manifest） | [`assets/datasheet/`](assets/datasheet/) |
| 可复算计算书 | [`tools/rfcalc.py`](tools/rfcalc.py) |
| 手册下载与校验 | [`tools/fetch_datasheets.py`](tools/fetch_datasheets.py) |
| 硬件选型专家 Skill（源） | [`skills/hardware-selection/`](skills/hardware-selection/)（已安装到 `~/.dsh/skills/`） |

## 电路设计特性

> 对于AI Native设计的考虑，使用嘉立创EDA进行电路设计，Agent工具采用Deepseek Harness + Claude Code 的组合 主力模型Deepseek-V4.1-Flash
> Agent通过CDP调试EDA软件
> 项目包含对于此项目的设计Skill，由本人设计的相关项目进行总结

## V1.0 设计文档（2026-12-11，最终 Layout 前）

| 文档 | 说明 |
|---|---|
| [hardware/docs/SCHEMATIC-DESIGN-SPEC.md](hardware/docs/SCHEMATIC-DESIGN-SPEC.md) | **原理图设计说明书（总）**：架构、电源、MCU/GPIO、射频链路、天线、验收、风险清单 |
| [hardware/docs/GPIO-MAP.md](hardware/docs/GPIO-MAP.md) | ESP32-C3-MINI-1-N4X 53 焊盘逐个核对 + strapping 约束 |
| [hardware/docs/DATASHEET-PIN-VERIFY.md](hardware/docs/DATASHEET-PIN-VERIFY.md) | 22 份器件手册 + 逐脚核对 + 19 条异常（P-01…P-19） |
| [hardware/docs/RF-CALC.md](hardware/docs/RF-CALC.md) | 3.5 M/144 M 滤波器、功放、加感线圈、天线长度全量可复算计算书 |
| [hardware/docs/ANTENNA-SELECTION.md](hardware/docs/ANTENNA-SELECTION.md) | 拉杆天线淘宝选型、长度建议、安装与调谐程序 |
| [hardware/bom/BUDGET.md](hardware/bom/BUDGET.md) | 逐料号核价与单板/小批量预算 |
| [hardware/docs/AUDIT.md](hardware/docs/AUDIT.md) | 各轮人工改动复核与 DRC 闭环记录 |

验收状态：**109 网络 / 0 单脚网 / DRC 0 / 7 页 format validate 0 error**。
