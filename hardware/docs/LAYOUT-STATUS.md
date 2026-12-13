# PCB Layout 状态（R7，2026-12-14）

> 板框 100×90 mm / 2 层；电源背面；8 个锁定锚点未动。
> R7 诊断结论：剩余 18 条 Clearance **不是舍入误差，而是布线引擎把走线/过孔直接压在插件焊盘上（0 mm 重叠）**。

## 1. 本轮验证

1. 读到板级规则：`pcb_Drc.getCurrentRuleConfiguration()` → `JLCPCB Capability(Two Layers Board)`，Spacing 矩阵（mm）：
   - Track–Track 0.102、Pad 类 0.152、Hole 0.176、Slot 0.3、Board Outline 0.3。
2. 用 `overwriteCurrentRuleConfiguration()` 把 107 个 0.152 值放宽到 0.15 再查 DRC：**Clearance 仍是 18**。
3. 逐条看明细（`explanation.param`）：
   - `(SENSE)` 走线到 `BZ1_1`：**0.003 mm**
   - `(BOOT_KEY)` 走线到 `J2_2`：**0 mm**
   - `(ANT_3V5)` 走线到 `Q8_2`：**0 mm**（Hole 也是 0 mm）
   - 过孔 `e818` 压 `J2_2`：0.039 mm；`e840` 压 `USB1_14`：0 mm
4. 即：这不是间距设置问题，是布线引擎**穿过插件焊盘/孔**。改规则无效，已回退规则改动（PCB 文件恢复到 R6 提交）。

## 2. 当前状态（与 R6 相同）

| 项 | 数值 |
|---|---|
| 未布线 | 40 网络 |
| Clearance | 18（全部 0–0.15 mm 的焊盘/孔重叠） |
| Connection | 237（GND 84 个孤岛 + 39 网残端） |
| 覆铜 | 2 块已填充 |

## 3. 为什么自动化到此为止

- 布线引擎输出 0 mm 重叠，属于引擎缺陷；重布同网络会复现（R3–R7 五轮验证）。
- GND 孤岛是走线把铜面切碎导致，`preserveSilos` 反而更差（429/276）。
- 剩下只能：交互式布线（GUI 点击）或人工布线；两者都需要在编辑器里逐个网络处理。

## 4. 截图

- 顶层：`layout/pcb-top-r5.png`、底层：`layout/pcb-bottom-r5.png`
