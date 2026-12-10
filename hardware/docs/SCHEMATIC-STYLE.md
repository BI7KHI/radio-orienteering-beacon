# 原理图绘制规范与视觉反馈闭环

> 本文件是 `hardware/eda/ARDF-Beacon-HW` 的绘图约定，也是"渲染 → 批评 → 修正"闭环的操作手册。
> 每轮迭代按 §5 的检查表打分，不达标就改，直到 §6 的验收条件全绿。

## 1. 视觉桥（让模型能"看见"）

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File hardware\tools\render.ps1 -Page P1
# -> hardware\docs\P1-render.png
```

原理：`openDocument` → `waitForDocumentReady` → `zoomToAllPrimitives` → 等 2.6 s →
`getCurrentRenderedAreaImage()`（PNG Blob）→ `sys_FileSystem.saveFileToFileSystem(路径, blob)`。
只有 CLI 启动的窗口能写任意路径（带 session id 才跳过白名单）。

拿到 PNG 后用 `read_image` 看，按 §5 打分，改，再渲染。**不看图就交付＝没验收。**

## 2. 坐标模型（错一次就白画）

| 项 | 规则 |
|---|---|
| 单位 | 10 mil（0.01 inch），原理图域 |
| Y 轴 | API 里 **y 向上**；写入时 API 自己做换算 |
| A4 | 1170 × 827；标题栏占右下约 400 × 150，**不要压** |
| 引脚坐标 | `sch_SourcePin.getGeometry({projectId, schematicName, pageName, primitiveId})` 返回**绝对**坐标 |
| 导线端点 | 必须与引脚坐标**完全相等**，没有吸附 |
| 导线形状 | 只能水平或垂直；斜线报 `WIRE_GEOMETRY_INVALID` |
| 连通 | T 型连接点需 ≥3 条线段端点，否则渲染成灰点、DRC 判悬浮 |

## 3. 器件取用（标准化优先）

1. 先 `lib_Device.getByLcscIds('C15850')` —— 直接拿标准库件，最稳。
2. 再 `lib_Device.search('100nF 0603 basic')` —— 带 `basic` 关键字会过滤到基础库。
3. **拒绝 `C99xxxxxxxx`** 这类社区伪编号（不能采购）。
4. 基础库没有合适封装时，才自建符号/封装，并在 BOM 里标注。

已知可用料号：10k=C25804、100k=C25803、1k=C21190、56k=C23206、100nF=C14663、
1µF=C15849、10µF=C15850、22µF=C45783、TPS562201=C90061、AMS1117-3.3=C2891839、
SMBJ15A=C357961、AO3401A=C5122001、PTC=C2680516、DC座=C14214、Si5351A=C3611175、
ESP32-C3-MINI-1=C5290152、25MHz=C9006、32.768kHz=C32346、TPS54331=C2071648。

## 4. 写入 API 的四个坑（都踩过）

| 坑 | 现象 | 正解 |
|---|---|---|
| `wire.add` 字段名 | 用 `points` → `WIRE_GEOMETRY_INVALID` | 用 **`line`**：`[[x1,y1],[x2,y2],...]` |
| `addNetFlag` 的 type | 用 `'POWER'` → `PARAM_INVALID` | 用枚举值 **`'Power'` / `'Ground'`** |
| `addNetLabel` | 写出的 `_NETLABEL_` `parentId` 为空 → validate 4 条 `REF_DANGLING` | **禁用网络标签**；用 `wire.net` 或电源符号 |
| `getGeometry` | 缺 `projectId` → `PARAM_REQUIRED` | 必带 `{projectId, schematicName, pageName}` |

电源符号方向：`rotation=0` 时 Power 引脚在**下**、Ground 引脚在**上**；要接上方引脚用 180 翻转。

## 5. 可读性打分表（每轮渲染后逐项打勾）

| # | 检查项 | 判据 |
|---|---|---|
| R1 | 文字不重叠 | 任意两个文本包围盒不相交 |
| R2 | 器件不压线 | 导线不穿过器件本体 |
| R3 | 电源符号方向正确 | 箭头朝上/地朝下，不压器件 |
| R4 | 端点落在引脚上 | 无灰色悬浮点 |
| R5 | 功能块分区清楚 | 块间 ≥120 单位，一条主线从左到右 |
| R6 | 位号/值可读 | 位号在上、值在下，长型号文本已隐藏 |
| R7 | 网络名不重复 | 电源轨已有符号就别再在导线上写同名 net |
| R8 | 图幅利用合理 | 内容居中偏上，不挤标题栏 |
| R9 | **有说明块** | 每页含标题行 + 3–5 条设计说明/公式，放在空白区、不压器件 |

低于 7 项及格就继续改。

### 5.1 说明块（每页必须有）

用 `sch_SourcePrimitiveText.add({text, x, y})` 写在页面空白处（页眉、左边距、或图纸下方空带），
格式固定：

```
P<n> <功能名>                         <- 标题行
<一句话作用 / 关键器件>
<关键公式：带代入值，如 Vout = 0.768 x (1 + 56k/10k) = 5.07 V>
<与规则的对应关系：如 25 MHz XTAL +-5 ppm 满足 T2.6 的 50 ppm>
<未关闭事项 / 版本备注>
```

行距 22 单位，字号默认。**写完必须渲染确认没有压到器件或导线**，压了就换空白区。

## 6. 验收条件（全绿才算完成一页）

1. `format validate --file <页>.esch2` → `summary.error == 0`（warning 可以，error 不行）。
2. 渲染图 R1–R8 全部通过。
3. 网表抽查：关键网络（电源、地、信号主干）引脚集合与设计意图一致。
4. 器件全部来自标准库真实 C 编号，或已注明自建原因。

## 7. 多 agent 并行规则

- **一页一 owner**：同一页永远只有一个 agent 写，写冲突靠任务板划分，不靠锁。
- 会话固定为同一个（`499645f0-…`），不要 open 新工程、不要 session close。
- 各 agent 只碰自己页的 `pageName`，跨页连接用同名 `wire.net` / 电源符号，不碰别人的图元。
- 每轮结束都渲染自己的页，别等收尾才看图。
