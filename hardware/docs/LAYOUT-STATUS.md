# PCB Layout 状态（R4，2026-12-14）

> 对象：`hardware/eda/ARDF-Beacon-HW/pcb/PCB1.epcb2`
> 板框：100 × 90 mm，2 层；能源/电源在背面，射频与 MCU 在正面。
> R4 关键进展：**覆铜填充找到 API 通道**（`engineConfig.pours`），GND 未连接从 159 降到 79；仍未到 DRC 全绿。

## 1. 锚点（8 个，四轮未动）

RF1(415,3370) / OLED1(3324.7,3465.2) / U3(3503.9,2755.9) / J10(3779.5,1456.7) / USB1(3779.5,2244.1) / SW1(3661.4,708.7) / ENC1(393.7,1771.7) / J9(157.5,551.2)。

## 2. R4 完成

1. **覆铜填充**：`PCB_PrimitivePour.create` 单独建边框不会稳定填充；把 `pours: [{layer:1,net:'GND'},{layer:2,net:'GND'}]` 传给自动布线引擎，作业完成后 `pcb_PrimitivePoured` = 2，铜层截图可见整片 GND。
2. **只填铜不布线**：`skipNets` 传全部 101 个网络 + `pours` 声明 → 作业 24 s 完成、只写回覆铜，不动已布走线。
3. GND 未连接：**159 → 79**。

## 3. 当前实测

| 项 | 数值 |
|---|---|
| 未布线网络 | 45 |
| 过孔 | 199 |
| 导线 | ~3092 mm |
| 覆铜 | 2 块，已填充 |
| Clearance Error | 23（TH Pad→Track 9、Hole→Track 5、Slot Region→Track 6、TH Pad→Via 2、Slot Region→Via 1） |
| Connection Error | 238（GND 79 + 约 45 个网络各 2–17 个残端） |

## 4. 仍卡住

- **自动布线不留全连通**：单网络作业对 +3V3(28)、USB_VBUS(17)、VC3_N(5) 等要么卡在 20%，要么完成后仍留残端；第二、三轮重跑不收敛。
- **79 个 GND 焊盘**被密集走线/间距切开，铺铜连不到；需要缝合过孔或局部调整。
- **23 条 TH/Hole 间距**：插件焊盘/槽孔与走线太近，需要改层或绕行。

## 5. 下一轮（R5）

1. 走 **CDP/GUI 通道**：`native-start.ps1` 以 `--remote-debugging-port=9222` 起 LCEDA，`cdp.mjs` 转发点击/快捷键 —— 用界面里的“重建覆铜”和交互式布线补掉 API 做不到的部分。
2. GND 缝合过孔（每个 GND 焊盘附近打 1–2 个地孔）。
3. 23 条 TH/Hole 间距逐条改层/绕行。
4. 终检 `pcb_Drc.check` + 未布线=0，出 Gerber 与终版截图。

## 6. 截图（R4，已填充覆铜）

- 顶层：`layout/pcb-top-r4.png`
- 底层：`layout/pcb-bottom-r4.png`
