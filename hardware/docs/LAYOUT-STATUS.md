# PCB Layout 状态（R5，2026-12-14）

> 对象：`hardware/eda/ARDF-Beacon-HW/pcb/PCB1.epcb2`
> 板框 100×90 mm / 2 层；电源在背面，射频与 MCU 在正面；8 个锁定锚点三轮未动。
> R5：用 rip-up 参数把高扇出网络布通，Clearance 46→18；但布线/间距互相拉扯，仍未到 DRC 全绿。

## 1. 本轮做了什么

1. **rip-up 布线参数**：`rounds:10, pfPasses:8, maxRip:3, cluster:[200,400], clusterTries:4`。
   - `+3V3`（28 残端）一次布通、残端归零；此前 90 s 卡在 20%。
2. 用同配方重布 43 个残端网络：多数 completed，`USB_VBUS`/`USB_VBUS_DEV`/`VC1_N`/`VC2_N`/`BZ_N` 仍会挂住（作业返回空、编辑器里残留）。
3. 覆铜用 `skipNets=全网络 + pours` 重填两次（`poured=2`）。
4. 按网络删除违规走线并用 16 mil 重布：**Clearance 46 → 18**。

## 2. 当前实测

| 项 | R4 | R5 |
|---|---|---|
| 未布线网络 | 45 | **40** |
| 过孔 | 199 | 200 |
| 导线 | 3092 mm | 3114 mm |
| Clearance | 23 | **18** |
| Connection | 238（GND 79） | 233（GND 81 + 39 网） |
| 覆铜 | 2 已填 | 2 已填 |

## 3. 结论：headless 自动布线到这里是天花板

- 多布一个网络 → Clearance 涨；删线重布 → Connection 涨。两套指标在 **18–46 / 207–238** 区间来回，三轮（R3/R4/R5）没有收敛到 0。
- 高扇出网络（USB_VBUS 17、VC3_N 5、VC1/VC2、BZ_N）会直接把作业挂死，编辑器里留残留作业。
- GND 覆铜已填充，但约 80 个 GND 焊盘被密集走线切断，铺铜连不到；API 没有“重建覆铜/热焊盘”能力。

## 4. 需要换的手段（R6）

| 手段 | 说明 |
|---|---|
| CDP/GUI 通道 | `viewer/native-start.ps1`（`--remote-debugging-port=9222`）+ `cdp.mjs` 转发点击，用界面里的交互式布线与“重建覆铜”补 API 做不到的部分 |
| 人工介入 | 在编辑器里对 40 个网络做交互式布线（3.5 MHz 板子，手工布 40 个网络约 1–2 小时） |
| 降级交付 | 接受 18 条 TH/Hole 间距 + 40 网络飞线，出“布局 + 部分布线”评审版，不宣称 DRC 通过 |

## 5. 截图

- 顶层：`layout/pcb-top-r5.png`（GND 已填充，走线密度可见）
- 底层：`layout/pcb-bottom-r5.png`
