# PCB Layout 状态（R6，2026-12-14）

> 板框 100×90 mm / 2 层；电源在背面；8 个锁定锚点未动。
> R6：打通 **CDP → 渲染进程 → 内部 API** 通道，找到隐藏的 `pcb_PrimitivePour.rebuildAllCopperRegions()`；但重建覆铜并不能修复 GND 连通（84 个焊盘仍孤立）。

## 1. 本轮打通的能力

1. 以 `--remote-debugging-port=9222` 重启 LCEDA 并直接打开工程，`/json/list` 拿到 editor 页面。
2. CDP `Runtime.evaluate` 里 `window._EXTAPI_ROOT_` 就是 `eda` 命名空间（`pcb_Document`/`pcb_PrimitivePour`/`pcb_Drc` …）。
3. `_EXTAPI_ROOT_.pcb_PrimitivePour` 上有**文档里没有的**四个方法：
   - `rebuildAllCopperRegions()`
   - `rebuildCopperRegionsByLayer(...)`
   - `rebuildPlaneCopperRegions(...)`
   - `rebuildCopperRegionsByIds(...)`
4. 调用 `rebuildAllCopperRegions()` 成功返回两块覆铜的填充多边形，`pcb_Document.save()` 落盘。

## 2. 验证结果

| 操作 | Clearance | Connection | GND |
|---|---|---|---|
| 重建前 | 18 | 237 | 84 |
| `rebuildAllCopperRegions` 后 | 18 | 237 | 84 |
| `preserveSilos:true` + 重建 | 18 | **429** | **276** |
| 改回 `preserveSilos:false` + 重建 | 18 | 237 | 84 |

结论：GND 的 84 个孤立焊盘不是“覆铜没重建”，而是**被走线切开的局部铜岛**（silo 被移除）。`preserveSilos:true` 会保留孤岛但 DRC 反而更差，不可取。

## 3. 当前状态

- 未布线 40 网络；Clearance 18（TH/Hole/Slot 与走线/过孔）；Connection 237（GND 84 + 39 网残端）。
- **仍不是 DRC 通过的交付物。**

## 4. 下一步选项（需要拍板）

1. **CDP 驱动 GUI 交互布线**：用 CDP `Input.dispatchMouseEvent` 在编辑器里点菜单/走线，逐个补 40 个网络与 GND 缝合；工作量最大但自动化程度最高。
2. **人工在编辑器里布这 40 个网络**（1–2 小时）。
3. **降级交付**：出“布局 + 部分布线”评审版 + DRC 例外清单，不宣称通过。

## 5. 截图

- 顶层：`layout/pcb-top-r5.png`、底层：`layout/pcb-bottom-r5.png`（R5 铜层，本 R6 仅重建填充，版图不变）
