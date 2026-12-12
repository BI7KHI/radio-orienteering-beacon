# RADIO-ORIENTEERING-BEACON

> 用于无线电定向运动（ARDF）的低成本 3.5 MHz 信标，面向比赛与训练。
> **v1.0 首版（2026-12-13）**：单波段 80 m 发射机，6 页原理图，已完成手册级审计与逐行核价。

## 功能

- **3.510–3.600 MHz 单频发射**，10 kHz 步进，A1A 键控等幅载波
- **PA 输出约 4 W**（12.109 V / 18 Ω），经 LPF 后天线口约 3.37 W；GPIO21 PWM 可连续下调功率
- **ESP32-C3-MINI-1** 主控，BLE 配置 + 板载 0.96″ OLED + 旋转编码器离线设置
- **3S 18650 供电**：BQ25792 升降压充电（USB-C PD 12 V 受电，CH224Q）、BQ77915 保护与均衡
- 电池电压 / NTC 温度采样；有源蜂鸣器提示
- 单板电子料 **¥141.11**，整机（含天线/电池/外壳）约 **¥707**（5 片试制摊薄）

## 硬件架构

| 环节 | 方案 |
|---|---|
| 主控 | ESP32-C3-MINI-1-N4X（BLE + 原生 USB） |
| 时钟 | Si5351A-B，25 MHz 晶振，CLK0 = 3.5 MHz |
| 驱动 | UCC27517（12 V 栅极驱动） |
| 功放 | IRF510PBF Class-C，TPS552872 提供 12.109 V/1 A，FA-T220 散热器 |
| 输出 | 18→50 Ω L 匹配 + 7 阶 C0G LPF（插损 0.71–0.81 dB，2f −49 dB） |
| 天线 | 8 m 垂直拉杆 + 底部加感 + 1:4 un-un，BNC 接口 |
| 电源 | 3S 18650 → 保护 → 主开关 → 12 V → TPS562201 5.07 V → AMS1117 3.3 V |

## 设计状态（v1.0）

| 项 | 值 |
|---|---|
| 图页 / 位号 | 6 页 / **172 位号** |
| 网表 | **101 网络 / 496 已连引脚 / 44 个刻意 NC / 0 单脚网** |
| DRC | **6 页全部 0 项** |
| BOM | **77 行 / 172 位号**，全部有价 |
| 电子料 | **¥141.11/板**（立创 10–100 档） |
| 已知限制 | 见 [`SCHEMATIC-DESIGN-SPEC.md`](hardware/docs/SCHEMATIC-DESIGN-SPEC.md) §11（D7 结电容、GPIO8 strapping、PA 上电窗口等 10 项） |

**v1.0 修复的两处确认错误**

1. **D10 蜂鸣器续流二极管反接**（原 K=`BZ_N`、A=`+3V3`，正偏并在蜂鸣器两端，Q13 导通时形成无限流短路）→ 已旋转 180°，K=`+3V3`、A=`BZ_N`。
2. **R31 100 kΩ → 10 kΩ**：GPIO8（ENC_A）是启动 strapping 脚，原 100 k×100 nF 的 10 ms 时间常数与 EN 的 10 ms 相同，复位释放时 GPIO8 恰在门限上，容差最坏会进入下载模式 → 改 10 k 后 τ=1 ms，裕量充足。

## 文档

| 内容 | 位置 |
|---|---|
| 原理图设计说明书（v1.0） | [`hardware/docs/SCHEMATIC-DESIGN-SPEC.md`](hardware/docs/SCHEMATIC-DESIGN-SPEC.md) |
| 审计报告（含手册依据与修复记录） | [`hardware/docs/AUDIT-v1.0.md`](hardware/docs/AUDIT-v1.0.md) |
| 射频系统方案 | [`hardware/docs/RF-System.md`](hardware/docs/RF-System.md) |
| 可复算计算书 | [`hardware/docs/RF-CALC.md`](hardware/docs/RF-CALC.md) + [`hardware/tools/lpf_calc.py`](hardware/tools/lpf_calc.py) |
| GPIO 映射 | [`hardware/docs/GPIO-MAP.md`](hardware/docs/GPIO-MAP.md) |
| 选型决策 | [`hardware/docs/SELECTION-V2.md`](hardware/docs/SELECTION-V2.md)、[`BMS-SELECTION.md`](hardware/docs/BMS-SELECTION.md)、[`ANTENNA-SELECTION.md`](hardware/docs/ANTENNA-SELECTION.md) |
| 手册逐脚核对 | [`hardware/docs/DATASHEET-VERIFY-V2.md`](hardware/docs/DATASHEET-VERIFY-V2.md)、[`P1-BMS-DATASHEET-CHECK.md`](hardware/docs/P1-BMS-DATASHEET-CHECK.md) |
| BOM 与成本 | [`hardware/bom/BOM.md`](hardware/bom/BOM.md)、[`BOM-COSTED.csv`](hardware/bom/BOM-COSTED.csv) |
| 预算 | [`hardware/bom/BUDGET.md`](hardware/bom/BUDGET.md) |
| EDA 工程 | [`hardware/eda/ARDF-Beacon-HW/`](hardware/eda/ARDF-Beacon-HW/) |
| 器件手册 | [`assets/datasheet/`](assets/datasheet/) |

> 旧版（V1 双波段 144 MHz）方案保存在 [`assets/documents/Hardware-Solution.md`](assets/documents/Hardware-Solution.md)，
> 仅作历史记录，其 144 MHz 部分不实施。

## 工具

- `hardware/tools/lc.py` — LCEDA CLI 稳定调用封装（PowerShell 抓不到该 GUI 程序的 stdout，用 Python 子进程）
- `hardware/tools/audit_v1.py` — 从 CLI dump 做结构审计（网络/引脚/属性缺项）
- `hardware/tools/report_by_page.py` — 逐页器件/网络报告
- `hardware/tools/bom_cost_v1.py` — BOM 逐行核价与分类汇总
- `hardware/tools/pdf_extract_all.py` — 数据手册批量转文本
- `hardware/tools/lpf_calc.py` — LPF/PA 计算书（S 参数、插损、谐波）

## 声明

使用嘉立创 EDA 专业版（V4.1.126）设计；Agent 通过 CLI 驱动编辑器完成设计、审计与导出。
原理图为**首版（v1.0）**，PCB 尚未布局；上板前请先处理 `SCHEMATIC-DESIGN-SPEC.md` §11 的已知限制与 `BOM.md` §4 的替换料号。
