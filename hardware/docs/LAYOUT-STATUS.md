# PCB Layout 状态（R3，2026-12-14）

> 对象：`hardware/eda/ARDF-Beacon-HW/pcb/PCB1.epcb2`
> 板框：100 × 90 mm，2 层（用户已定）
> 本轮：焊盘间距清零、按规则逐网络布线、双面 GND 覆铜边框已加；**距 DRC 全绿还差 GND 覆铜填充与约 45 个网络**。

## 1. 锁定锚点（8 个，三轮均未移动）

| 位号 | 位置 (mil) | 说明 |
|---|---|---|
| RF1 | (415, 3370) | 天线 SMA |
| OLED1 | (3324.7, 3465.2) | OLED |
| U3 | (3503.9, 2755.9) | ESP32 模组 |
| J10 | (3779.5, 1456.7) | USB-C PD |
| USB1 | (3779.5, 2244.1) | USB 设备口 |
| SW1 | (3661.4, 708.7) | 电源开关 |
| ENC1 | (393.7, 1771.7) | 编码器 |
| J9 | (157.5, 551.2) | 电池接口（背面） |

## 2. 本轮完成

1. **焊盘间距清零**：DRC 驱动的“推开”循环（每次把碰撞对中未锁定的那颗沿连线方向推 150 mil，最多 10 轮），把 19 条焊盘互压全部消掉 → Clearance 0。
2. **按规则逐网络布线**：`engineConfig.rules = {clearance:8, padClearance:8, edge:20, holeToHole:16, via:{d:24,h:12}}`，电源网络 `width:40`、信号 `width:10`；100 个非 GND 网络逐个跑，**87 个完成**。
3. **GND 覆铜边框**：`pcb_MathPolygon.createPolygon(['R',10,3535,3917,3523,0,70])` + `PCB_PrimitivePour.create('GND', 1|2, ...)`，两层各一块（`铺铜区域 2`）。
4. **违规网络重布**：把 Clearance 违规涉及的 21 个网络删线重布（clearance 16），Clearance 66 → 23。

## 3. 当前实测

| 项 | 数值 |
|---|---|
| 器件 | 171（顶 67 / 底 104） |
| 未布线网络 | 45 |
| 过孔 | 199 |
| 导线 | 3091.7 mm |
| 覆铜区域 | 2（**未填充**） |
| DRC | Clearance **23**、Connection **237** |
| Connection 构成 | GND 约 159（覆铜未填充）+ 其余网络残端 |

## 4. 阻塞点

- **覆铜填充没有 API**：`PCB_PrimitivePour.create` 只建边框；`PCB_PrimitivePoured` 只有删除填充的方法，没有 rebuild；关掉重开也不会自动填。需要在编辑器里手动“重建覆铜”，或找到内部命令。
- 因此 GND 的 159 条 Connection Error 不能靠 API 消掉；GND 单网络布线会卡在 20%（143 个焊盘）。
- 剩余 23 条 Clearance 集中在 TH Pad/Hole 与走线之间（插件焊盘、槽孔区）。

## 5. 下一轮（R4）

1. 解决覆铜填充：优先找 GUI 重建命令（`dmt`/内部 command），或改为“GND 用宽线主干 + 局部铺铜”的折中。
2. 用 16 mil clearance 重布剩余 45 个网络，逐条消掉 Connection Error。
3. 修 23 条 TH/Hole 间距：把穿过插件焊盘的走线改层或绕行。
4. 终检 `pcb_Drc.check` + `getPcbInfoFile` 未布线=0，出铜层截图与 Gerber。

## 6. 证据

- 布局截图：`layout/pcb-top-r2.png`、`layout/pcb-bottom-r2.png`（R2，排布版）
- 本轮铜层状态：`hardware/docs/layout/pcb-top-r3.png`、`pcb-bottom-r3.png`
