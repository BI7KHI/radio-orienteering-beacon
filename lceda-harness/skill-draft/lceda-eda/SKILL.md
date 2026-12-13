---
name: lceda-eda
description: 驱动本机嘉立创EDA专业版（LCEDA Pro）做原理图/PCB 的读写、检查与导出时使用：经 lceda-pro CLI 的 invoke 在编辑器里执行 JS，调 eda.* 扩展 API。覆盖会话管理、Source/画布分层、写后时序屏障、网表/DRC 校验、eprj3 文件闸门、禁用动作、人类绘图惯例（PLAYBOOK）与观察窗协作。
whenToUse: 要自动化 LCEDA Pro（放器件、连线、改 PCB、跑 DRC、导 Gerber/BOM）、要按人类风格画图/布局、要开观察窗让人介入，或 lceda-pro 返回空结果、网表为空、画布 API 报「没有相关订阅」时。
---

# lceda-eda（嘉立创EDA专业版 CLI 通道）

前提：客户端已安装，`lceda-pro --help` 能打出 `JLCEDA Pro 4.x` 与命令表。CLI/API 随版本演进，**本文的签名都要用 `doc api` 现场复核**。

```powershell
$exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
```

## 0. 三条最容易犯的错

1. **裸调 `doc api`**：一次输出数百 KB，直接爆上下文。永远带 `--class-name` 或 `--search`。
2. **PowerShell 抓不到 stdout**：`$x = & $exe ...` 得到空串。必须 `| Out-String`（或 `Start-Process -RedirectStandardOutput`）。
3. **把 `ok:true` 当成功**：它只表示 JS 跑完了。业务判据要在脚本里 `throw` 或返回结构化结果。

## 1. 会话生命周期

```powershell
& $exe open --path 'C:/path/proj.eprj3' --headless true | Out-String   # 拿 sessionId
& $exe session list | Out-String
& $exe invoke --session <id> --code-file .\script.js --timeout 180000 | Out-String
& $exe session close --session <id> --destroy | Out-String
```

- 一任务一会话；结束必关，否则窗口/进程堆积。
- **`open` 之后不要立刻 `getCurrentProjectInfo`**：工程树要几百 ms~几秒才填充，`data` 可能为空、`data[0].pcb` 可能为 `null`。轮询到 `data[0].pcb.uuid` 存在再用（实测 0.5–3 s）。
- `.eprj`（V2 格式）在 headless 下工程树**永远不就绪**：先用 GUI 打开升级并另存，再自动化处理副本。
- **不要碰用户自己开的窗口**（`origin:"user"`）：会在用户屏幕上抢焦点、可能丢未保存编辑。
- `session abort` 是最后手段（未保存编辑会丢）；`stop` 会停掉整个服务、影响所有窗口。
- 优先 `.eprj3`：`open` 后与磁盘**双向同步**（磁盘改自动重载、编辑器保存自动落盘）。`.eprj2` 是 SQLite，**禁止直接改文件**。

## 2. 先发现，别背签名

```powershell
& $exe doc api --search netlist | Out-String
& $exe doc api --class-name SCH_SourcePrimitiveComponent | Out-String
& $exe doc api --class-name SCH_SourcePrimitiveComponent --method-name add | Out-String
& $exe doc format --class-name TPcbLine | Out-String
& $exe --search export | Out-String
```

`doc api` 的 remarks 里常带「推荐用法/坑」和可运行 example，**读它比读这里准**。

## 3. 分层：Source 优先，画布要用先开文档

| 需求 | 用 |
|---|---|
| 放/改/删器件、导线、网络标签 | `sch_SourcePrimitive*`（**不需要打开图页**） |
| 读网表 | `sch_Netlist.getNetlist('JLCEDA')`（JSON）或 `'Protel2'`（按网络分组文本） |
| PCB 图元/网络/DRC/飞线 | `pcb_*`（**必须先 `openDocument` + `waitForDocumentReady`**） |
| 导出 | `sch_ManufactureData` / `pcb_ManufactureData` |

画布层前置（缺一步就报「指定的主题消息在对应的画布内没有相关订阅」）：

```js
const tab = await eda.dmt_EditorControl.openDocument(docUuid);
await eda.dmt_EditorControl.waitForDocumentReady(docUuid, 20000); // 返回 true 才继续
```

## 4. 写后时序（实测坑，必守）

1. 写完 Source，**不要立刻读网表/DRC**：实测 `getNetlist` 会返回空串。
2. `await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 })` 是必要不充分条件。
3. 真正要读网表时：`closeDocument(页)` → `openDocument(页)` → `waitForDocumentReady` → 再读。
4. 验证本次写入，用 Source 的 `get` / `getGeometry`，不要用网表反推。

## 5. 器件与库

```js
const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
const [dev] = await eda.lib_Device.searchByProperties({ supplierId: 'C1523' }, undefined, undefined, undefined, 1, 1);
// 或按 C 编号批量：eda.lib_Device.getByLcscIds([...])
```

- 搜索依赖在线后端；`HALF_OFFLINE` 可用，纯离线可能抛 `DOCUMENT_NOT_READY` / `INTERNAL_ERROR`。失败不要死循环重试，降级为「用工程库已缓存器件」或向用户确认。
- 放置锚点 ≠ 器件中心，也不含引脚长度：先 `LIB_Symbol.getGeometry` 取包围盒与引脚相对坐标，放完用 `SCH_SourcePin.getGeometry` 复核。

## 6. 单位与坐标

- 原理图域：`0.01 inch`（10 mil）；PCB 域：`mil`；角度逆时针为正。
- eprj3 本地文件的原理图**坐标是 Y 向上**（y 取反 + `up` 标记），PCB 不翻。
- 导线必须**水平/垂直**，端点坐标必须**完全一致**才连通（无吸附）；T 型连接要先在交点拆段。

## 7. 禁止 / 需人工确认

| 动作 | 原因 |
|---|---|
| `remove` + `add` 改器件 | `Unique ID` 变，PCB 关联断；用 `update` / `replace` |
| 直接改 `.eprj2` / `.eprj` | 工程损坏；改造走 `.eprj3` |
| `placePcbOrder` / `placeSmtComponentsOrder` | 真实下单，涉及费用 |
| `deleteProject` / `session abort` / `stop` | 不可逆或影响他人窗口 |
| `properties` 回传 `Symbol`/`Device`/`Unique ID` | 保留键，整次 `PARAM_INVALID` |

## 8. 门禁（按顺序，全过才算完成）

1. `lceda-pro format validate --file <写出的 .esch2/.epcb2>` → 零 ERROR（eprj3 路线）。
2. 网表 diff：器件数 / 位号集合 / 关键网络引脚 == 期望。
3. `pcb_Drc.check(true, false, false)` → `true`；不通过时 `checkDetailed` 定位。
4. 产物存在且非空（Gerber/BOM/坐标…），路径回报给用户。

## 9. 常见症状 → 处置

| 症状 | 原因 | 处置 |
|---|---|---|
| `Cannot read properties of null` | PCB 图元 API 在未开文档时调用 | 先 `openDocument` + `waitForDocumentReady` |
| 「主题消息在画布内没有相关订阅」 | 同上（DRC/飞线/区域查询） | 同上 |
| `getNetlist` 返回 `""` | 写后缓存作废 | 屏障 + 重开图页 |
| `PARAM_INVALID` | `properties` 里带了保留键 | 剔除 `Symbol/Device/Unique ID/Footprint*` |
| `REQUEST_TIMEOUT` | 长任务（自动布线） | 改作业模型 + 轮询 `getAutoJobStatus`；代码不会因超时中断 |
| `DOCUMENT_NOT_READY` | 库列表/文档未就绪 | 等 1–2 s 重试一次，仍失败则降级 |
| `invoke` 超过 `--timeout` 仍不退出 | 渲染进程卡住 | **外部看门狗**：到点 `Stop-Process` 杀 CLI 进程；超时不会自动中断代码 |
| `saveFileToFileSystem` 抛权限错 | 缺 `--ext-uuid eda` | 写文件类 invoke 一律追加 `--ext-uuid eda` |
| 截图全白 | 没缩放 / 渲染未完成 | 先 `zoomToAllPrimitives()`，等 ≥2.5 s 再截 |

## 10. 模板：读 + 写

```js
// read.js —— 工程树 + 网表 + PCB 概览
const out = {};
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0], p = b.schematic.page[0];
await eda.dmt_EditorControl.openDocument(p.uuid);
out.schReady = await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000);
const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
out.components = Object.keys(net.components || {}).length;
await eda.dmt_EditorControl.openDocument(b.pcb.uuid);
out.pcbReady = await eda.dmt_EditorControl.waitForDocumentReady(b.pcb.uuid, 20000);
out.pcbComponents = (await eda.pcb_PrimitiveComponent.getAll()).length;
out.drcPassed = await eda.pcb_Drc.check(true, false, false);
return out;
```

```js
// write.js —— 放器件（Source 层）
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0], p = b.schematic.page[0];
const [dev] = await eda.lib_Device.searchByProperties({ supplierId: 'C1523' }, undefined, undefined, undefined, 1, 1);
const res = await eda.sch_SourcePrimitiveComponent.add({
  projectId: info.uuid, schematicName: b.schematic.name, pageName: p.name,
  libraryUuid: dev.libraryUuid, name: dev.name, x: 120, y: 120, rotation: 0, mirror: false
});
if (!res.ok) throw new Error(JSON.stringify(res.error));
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 });
return res.value; // { primitiveId, designator }
```

## 11. 人类绘图惯例（先读 PLAYBOOK）

同目录 `PLAYBOOK.md` 是从本机 6 个真实工程归纳的**风格规则**（图幅、电源符号、连线密度、连接器贴边、定位孔孔径与内缩、旋转正交化、铜皮数量）。画图/布局前先读它，按 H-xx 编号引用规则；生成后跑它的 §C 自检清单。

要点速记：
- 原理图：A4 默认；电源/地用符号元件；相邻引脚用导线；旋转只用 0/90/180/270；位号前缀固定。
- Layout：2 层 + 通孔过孔；定位孔 ≥3 个、四角对称、3.2–4.0mm、无网络、多层；连接器贴边朝外、旋转正交；默认顶底各一块 GND 铜。

## 12. 自我迭代（回写协议）

本 skill 是**活文档**：每次任务结束把观察写回，重复出现才升级为规则。

```
lceda-eda/
├── SKILL.md            # 事实与操作规程（稳定）
├── PLAYBOOK.md         # 风格/惯例（随语料增长）
├── rules.json          # 已提升规则（id/tag/证据工程/置信度）
├── observations.jsonl  # 只追加的观察轨迹
└── tools/obs.py        # add / report / promote
```

收尾三件事：

```powershell
# 1) 记一条观察（必须带证据：数值、文件名、API 返回）
python "$env:USERPROFILE\.dsh\skills\lceda-eda\tools\obs.py" add `
  --project "XT30 POE Adaptor" --tag layout/hole `
  --observed "4 个定位孔，3.9mm，无网络，多层" --evidence "PcbInfoFile 挖槽区域=4"

# 2) 看哪些 tag 已在 >=3 个工程复现
python "$env:USERPROFILE\.dsh\skills\lceda-eda\tools\obs.py" report

# 3) 提升为规则，并手工把措辞写进 PLAYBOOK 对应小节
python "$env:USERPROFILE\.dsh\skills\lceda-eda\tools\obs.py" promote --tag layout/hole `
  --rule "定位孔：四角对称、3.2-4.0mm、无网络、多层" --confidence high
```

规则：
- **一次出现只记观察，不写规则**；≥3 个不同工程复现才 `promote`。
- 新规则与旧规则冲突 → 用新证据覆盖，`rules.json` 保留版本号，PLAYBOOK 里注明「旧规则作废原因」。
- 只写**可验证的事实**（数值、API 行为）；主观审美（「这样好看」）不要进 PLAYBOOK。
- 仓库副本是源、`~/.dsh/skills/lceda-eda` 是部署：改完用 `tools/sync.ps1 push` 发布，回收线上积累用 `pull`。

## 13. 可视化与人工介入

观察窗有两层，都指向本地服务：

- **DSH 侧栏面板**（已装 `@local/dsh-lceda-view`）：侧栏开始页「嘉立创 EDA 观察窗」卡片；面板**只显示实时画面**（`http://127.0.0.1:7800/native`），没有对话、没有观察切换——人机对话就在当前 session 里。
  - 画面就是 EDA 本体：点/拖/右键/滚轮都能编辑，5–8 fps；
  - 仪表盘（阶段/日志/暂停/通过）仍在 `http://127.0.0.1:7799`，需要时单独开。
- **独立仪表盘**：`lceda-harness/viewer/`（`node server.mjs --session <id>`），可点截图写批注。

桥的能力（Agent 直接用 HTTP 调）：
- `POST /state`：推 `project/stage/status/stages/log`；
- `GET /control?since=<id>`：读人工指令（pause/resume/step/approve/reject/abort/note）；
- `POST /note`：人写的批注；
- `POST /reset`：清空状态与截图。

Agent 的职责：
1. 每个 stage 开始/结束 `POST /state` 推 `stage/status/log`；
2. stage 边界 `GET /control?since=<id>` 读人工指令，**pause 时必须在边界停住**；
3. 危险动作前把 `status` 设为 `waiting-approval`，等到 `approve` 再继续；
4. 人要求接管时 `activate` 打开窗口并保持 `paused`，改完重新读盘再继续。

截图三要件（观察模式）：`zoomToAllPrimitives()` → 等 ≥2.5 s → `getCurrentRenderedAreaImage()` → `saveFileToFileSystem(..., --ext-uuid eda)`。服务端会自动从 `lceda-pro session list` 挑最近的活会话。

## 14. 工作流启动（LCEDA 没开也能一把跑起来）

**一条命令**：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File lceda-harness\viewer\flow.ps1 -Project "C:/path/proj.eprj2"
```

它依次做五件事，每一步都可重入（已经活着就跳过）：

1. `9222` 不通 → `Start-Process lceda-pro --remote-debugging-port=9222`（**可见**窗口）
2. `7799` 不通 → 起 `viewer/server.mjs`（观察仪表盘）
3. `7800` 不通 → 起 `viewer/cdp.mjs`（画面/输入桥）
4. `lceda-pro open --path <工程>`（**不要加 `--headless`**）
5. 按工程名 `POST /select {match:"<工程名>"}`，把桥切到那个窗口

完成后：

- DSH 侧栏「嘉立创 EDA 观察窗」→ **操作** 标签就是这台 EDA 的实时画面；
- Agent 的每次 `invoke`（切页、放置、布线）立刻反映在画面里——实测切图页后帧从 39 KB 变 268 KB；
- 人可以直接在面板里改，Agent 用 `session list` 重新读盘继续。

**硬约束（踩过）**：

| 约束 | 说明 |
|---|---|
| **headless 不可投屏** | 对隐藏窗口 `Page.captureScreenshot` 会挂起（实测 60 s+ 无返回）。要同步画面必须开可见窗口 |
| 目标匹配靠标题 | `/select` 用工程名子串匹配窗口标题；同名多窗口取最新。flow 会重试 20 s 等标题变成「路径 \| 嘉立创EDA」 |
| 首次弹更新框 | 「存在新版本…是否下载」会挡住画面；flow 在打开后 10 s 内反复 `/dismiss` 自动点「取消」。也可设 `config.json` 的 `CHECK_UPDATE=false` 永久关闭 |
| 9222 无鉴权 | 只绑 `127.0.0.1`；不用时关掉 EDA 实例 |
| 会话仍在 CLI 侧 | 投屏只影响“看得见”，写入仍走 `invoke`；两者操作同一窗口时才有同步效果 |

排错顺序：`GET :9222/json/list` 有 page → `GET :7800/targets` 的 `current.title` 含工程名 → `GET :7800/frame` 返回 jpeg。

**投屏实现的两个关键点（踩过）**：

1. **右键必须给 `buttons` 位掩码**：`Input.dispatchMouseEvent` 的 `buttons` 要和 `button` 对齐（左 1 / 右 2 / 中 4）。全都传 `1` 会把右键当左键，菜单出不来。
2. **别用高频 `captureScreenshot` 驱动画面**：每次强制截图都会让真实窗口重栅格化，表现为窗口一角反复闪白。改成 `Page.startScreencast`（只在页面真的绘制时推帧）为主 + 4 s 一次的兜底截图；`GET :7800/status` 的 `captures` 计数可观察强制截图次数。要确认闪烁是否来自投屏，可 `Get :7800/calm?on=1` 暂停推送。

## 15. 官方资料（先查这里，别猜）

| 资料 | 地址 |
|---|---|
| **命令行客户端**（命令表、退出码、invoke 模型） | https://prodocs.lceda.cn/cn/api/guide/cli.html |
| 扩展 API 参考（SYS_/DMT_/SCH_/PCB_ 全量签名） | https://prodocs.lceda.cn/cn/api/reference/pro-api.html |
| 开发指南（如何开始 / 调用 API / 错误处理 / 接口稳定性） | https://prodocs.lceda.cn/cn/api/guide/ |
| 扩展配置 extension.json | https://prodocs.lceda.cn/cn/api/guide/extension-json.html |

用法：本地 `doc api --search/--class-name` 拿到的签名与 remarks 是**当前版本**的权威；
官网是**设计意图与语义**的权威（错误码表、稳定性等级）。两者冲突时以本地为准，并把差异记进 observations。

## 16. 原理图连线的可靠性（实测，最容易白干的一节）

画完不等于连上。**必须用网表验证**：`sch_Netlist.getNetlist('JLCEDA')` 里每个 component 的
`pinInfoMap[pin].net` 就是该脚的最终网络名；同名即同一网络。

### 16.1 实测规则

| # | 事实 | 后果 |
|---|---|---|
| 1 | `wire.add` 每次调用 = 一个独立导线组 | **同一网络必须一次 add 画成一条折线**，或让每组都带**同一个 net 名** |
| 2 | 两组导线端点重合也**不会**自动合并 | 别指望"两段接上"；要么一次画，要么同名 |
| 3 | 导线端点落在引脚上才建立连接 | 端点坐标必须与 `SCH_SourcePin.getGeometry` 完全一致 |
| 4 | 导线从引脚身上**穿过**不算连接 | 必须"停"在引脚上 |
| 5 | T 型搭接不连通 | 被搭接的线段要在该点拆成两段，且两段仍需同名才能并入 |
| 6 | `place(rotation≠0)` / `replace()` 后引脚坐标有**浮点漂移**（如 639.989） | 手写整数坐标必挂；一律用 getGeometry 的原始值 |
| 7 | `net` 只是给该导线组起名，不主动并入别的网络 | 跨段连通靠"所有段同名"，不是靠传 net 就自动接 |

### 16.2 可靠画法（按这个顺序）

1. 放器件 → `getGeometry` 取**绝对引脚坐标（浮点原值）**，存进 `pins` 表。
2. 规划网络：每个网络 = `{name, [pin...]}`。
3. 逐网络画：**一个网络一次 `add`**，`line` 是串起该网所有引脚的一条折线（分支网络拆成"主干 + 分支"，
   每组都带同一个 `net` 名）。
4. 电源/地：`addNetFlag({type:'Power'|'Ground', net:'+3V3'|'GND'})`，同名自动合并（实测 GND 60+ 脚可靠）。
5. 画完必须验证：
   ```js
   await eda.sch_Document.waitForAllDocsConsistent({timeoutMs:40000});
   // 关键：网表在写入后是旧的，先 closeDocument 全部页 → 再逐页 openDocument → 再读
   const net = JSON.parse(await eda.sch_Netlist.getNetlist('JLCEDA'));
   // net.components[<gge>].pinInfoMap[<pin>].net
   ```
   判据：**目标网络的引脚集合与设计一致**；出现 `.net === null` 或 `$xNy` 单脚网 = 没接上。

### 16.3 症状 → 病因

| 症状 | 病因 |
|---|---|
| `pinInfoMap[pin].net` 为 `null` | 该脚没有任何导线端点落在上面 |
| 出现 `$1N44` 这类自动名且只有 1 脚 | 导线没落在引脚上，或两组导线端点重合但未同名 |
| 跨页信号只在一页出现 | 另一页没画同名 net 的导线 |
| 电源网络正常、信号全断 | 电源靠 net flag 合并，信号靠导线 —— 说明导线全没接上 |

## 17. 原理图交付流水线（本机已验证）

```
布局设计 → place/getGeometry → 按网络一次画线（带 net 名）
   → format validate（0 error 门禁）
   → sch_Drc.check(true,false,true)（ERC，error 级必须 0）
   → 渲染看板 render.ps1（视觉回环 R1–R9）
   → 网表核对接线（§16.2 第 5 步）
   → export BOM / 交付
```

配套脚本在项目里：`hardware/tools/render.ps1`（渲染）、`hardware/tools/audit.ps1`（ERC+封装+料号审核）、
`hardware/docs/SCHEMATIC-STYLE.md`（可读性 R1–R9 打分表与说明块规范）。

## 18. 连通性修复流水线（把"画了"变成"连上"）

工程：`hardware/tools/rewire_plan.py` + `hardware/tools/gen_apply.py`
（本项目实测：≥2 脚网络 55 → 78，单脚网络 127 → 17，GND 80 → 99 脚）

### 18.1 为什么要重画

`wire.add` **每组独立成网**（§16）。人画的图里一条网络往往由十几段分别 add 的导线组成，
网表里就是十几个单脚网。要连通只有两条路：

1. 一条网络**一次 add 画完**（折线，允许中途回到同一点）；
2. 所有分段**同名**。

### 18.2 流水线（四步，可重跑）

```
1) dump 引脚几何  -> hardening/docs/_pins.json   (含电源符号的引脚，flag=true)
2) dump 引脚网络  -> _nets_map.json              (pinInfoMap 的 net，用于取名字)
3) 规划            -> rewire_plan.py             -> _rewire_plan.json
      · 线段端点 + 引脚 + 电源符号引脚 → 并查集聚成"几何连通分量"
      · 每个分量取一个名字：优先电源名（GND/+3V3…）→ 次选分量内出现最多的已有网名
      · 每个分量 decompose 成若干折线（分支拆成多条，但**同名**）
4) 应用            -> gen_apply.py 生成 apply_<page>.js
      先删该页全部旧导线组（source 层 remove），再按规划重画
```

### 18.3 注意

- **删导线必须走 source 层**（`sch_SourcePrimitiveWire.remove`）；canvas 层 `delete()` 不落盘。
- 重画后**必须 close + open 所有页**再读网表，否则读到的还是旧网表。
- 同名分组会在画布上显示网络名（这是连通的代价）。看图嫌乱时关掉
  「设置 → 原理图 → 显示网络名称」，数据不受影响；不要为了好看去掉名字，那会直接断网。
- 电源/地优先用 `addNetFlag` 符号（同名自动合并），比给导线起名更稳、更好看。
- 规划器要容忍浮点漂移：引脚坐标与导线端点常常差 0.01~0.5，聚类阈值取 0.5~0.6 单位。

### 18.4 验收口径

| 指标 | 合格线 |
|---|---|
| `format validate` error | 0 |
| `sch_Drc.check` error 级 | 0 |
| 单脚网络 | 越少越好；剩下的必须是刻意 NC 或待接耦合端 |
| `pinInfoMap[pin].net == null` | 只允许 NC 引脚 |

### 16.4 引脚只认第一组导线（改接必须"先清后画"）

实测：一个引脚**只会绑定到第一个端点落在它上面的导线组**；之后再往同一个引脚加导线（哪怕换了网络名、哪怕把两组都连起来），
网表里该脚的网络都不会改变。

因此"改接一根线"的正确姿势是：

1. 找出**所有**端点落在该引脚上的导线组（扫 `.esch2` 的 `LINE`，按 `lineGroup` 归组，端点距引脚 < 0.6 单位）；
2. 把这些组全部 `sch_SourcePrimitiveWire.remove` 掉；
3. 再画一条新的折线，**两端就是两个引脚**（中间可任意折，但每段必须水平/垂直）。

只删"最近加的那一组"是不够的——历史上反复重画会在同一引脚叠出好几组，漏删一组，新线就白画。
本项目 P2 的 8 根 MCU 信号（VBATT_SENSE / NTC_SENSE / I2C / BOOT / USER / USB_DP / USB_DM）就是按这个方法一次性接通，
多点网络从 84 提到 88。

## 19. 按页显式网表布线（唯一可收敛的做法）

前 8 轮我试过"整页几何重画"：把现存导线段聚成连通分量再重画。**这条路会自我累积误差**——
每轮的输入是上一轮的输出，`wire.add` 的组不合并、引脚只认第一组（§16.4），
几轮之后连线被删光。最终状态：P1 从 43 段掉到 3 组、多点网络只剩 3 个。

### 19.1 收敛的做法

```
1) 手写该页显式网表 hardware/docs/netlist-<page>.json
     {"page":"P1_Power","nets":{"+12V":[["Q1","D"],["C1","2"],...]},
      "nc":[["U4","CKL2"]]}
2) gen_clean_rebuild.py 生成一份 JS：
     解全器件 No-Connect  →  删该页全部导线组  →  按网表铺命名短桩  →  复标 NC
3) 施加后 close+open 刷网表，逐网络核对脚数是否等于网表意图
4) 通过即冻结该页（记哈希），不再整页重画
```

### 19.2 桩式布线（stub-per-pin）

每个引脚沿它的 `side` 方向画 20 单位短桩，桩带网络名。

- **零短路风险**：短桩不跨器件、不压别的引脚；直线布线一定会压脚并把它绑进本网
  （实测把 +3V3 撑成 60 脚、把 GND 并进去）。
- **密集 MCU 页的正确画法**：网络标签式，和人工绘图习惯一致。
- 一步到位的连通性：同名即同网，折线/标签都省了。

### 19.3 关键顺序陷阱

`NO_CONNECT_BLOCKED`：**挂着 No-Connect 属性的引脚所在导线组删不掉**。
所以清场必须"先全器件解 NC → 再删线"，只解目标器件不够。
先删线再解 NC，会留下大量删不掉的旧组，和新桩叠在一起。

### 19.4 验收口径（本项目实测）

| 指标 | 值 |
|---|---|
| 清场后 SHOWFLOATING | 0 |
| 清场后 SHOWDANDLING | 0 |
| ERC error | 0 |
| 每页 format validate | 0 error |
| 网络脚数 | 与 netlist JSON 逐条相等 |

### 19.5 反例备忘

- 不要用"一条折线穿过全部引脚"代替短桩：折线会横穿器件体压到沿途引脚。
- 不要在同一天反复整页 apply：每次都会改变下一轮的输入。
- `component.update()` 移动器件会丢 device/footprint 绑定，必须 `replace()` 补回（会报 MISSDEVICE/MISSFOOTPRINT）。

## 20. 实线布线（A* 迷宫路由）——本项目最终采用

短桩式（§19）电气正确但不像人画的图。要"实线风格"，用
`hardware/tools/route_page.py`：

```
netlist JSON + 引脚坐标
  → 5 单位栅格，器件体内部与"其它网络的引脚格"设为不可通行
  → 每个网络 Prim 生成树，逐边 A* 布线（允许拐弯惩罚，不允许斜线）
  → 同列/同行 ≥3 引脚自动生成汇流排 + 下拉线（模拟人画 GND 排）
  → 全部线段装配成图，在 >=3 条线交汇处断成独立折线（结点自动出圆点）
```

### 20.1 最重要的一条：必须按"引脚归属"屏蔽

只屏蔽器件体不够——导线压过别的网络的引脚，该引脚就会被本网抢走。
实测漏了这层屏蔽时 `+12V` 从 15 脚涨到 **229 脚**，GND 被整个并掉。
需要维护 `cell -> 网络名` 映射，A* 里对 `foreign_pin(cell, net)` 直接拒绝。

### 20.2 汇流排

大 IC 的一排 GND 脚靠 A* 逐一绕行会很难看。对同列/同行、间距 ≤25、
数量 ≥3 的引脚：沿该列/行偏移 20 单位画一条母线，每个脚一根 20 单位下拉线。
这就是人工画 GND 排的做法。

### 20.3 网络名可见性的坑

参考工程里 `NET` 属性多数是 `valueVisible:false`（网络名不画在导线上）。
但**实测本项目 EDA 版本渲染时忽略这个标志**：把 6 页 271 条 NET 属性全改成
`false` 后重新打开渲染，网络名照样显示。

而且用文本方式批量改写 `.esch2` 有风险：本次改写后 P4/P6 的最后一条记录被截断
（`HEAD_NOT_JSON`）。结论：

- 想隐藏网络名，去编辑器设置里关，**不要**批量改文件；
- 真要改文件，先备份整个工程目录，改完必须 `format validate` 每页一次。

### 20.4 验收（本项目）

| 项 | 值 |
|---|---|
| format validate | 六页 0 error |
| ERC | 0 error / 6 warning（SHOWFLOATING 0） |
| 网络 | 69 个，68 个 ≥2 脚，1 个单脚 |

## 21. 混合布线：局部实线 + 网络标签（本项目最终形态）

纯实线（§20）在密集页会为了连通被迫拉长线，穿过器件、绕大圈。人画图的做法其实是：

| 场景 | 画法 |
|---|---|
| 相邻器件的短连接（跨度 ≤200、≤4 个脚） | A* 实线 |
| 跨页/跨模块/长连接 | 网络标签（20 单位短桩 + 网名） |
| 同列/行 ≥3 个引脚（如大 IC 的地排） | 汇流排 + 每脚下拉线 |

`route_page.py` 里就是 `LOCAL_SPAN = 200 / LOCAL_PINS = 4` 的判据。实测 P4 20 个网络里
16 个走实线、4 个转标签/汇流排，页面立刻像人画的。

### 21.1 两端器件必须单独屏蔽本体

用"引脚包围盒向内缩 6"做禁区，对 2 脚器件会缩成空集（两个引脚在同一直线上），
导线于是从电容/电阻**本体上横穿**。2 脚器件要单独处理：沿引脚连线方向缩 5、垂直方向 ±5
形成一个"条形"禁区。这是本轮用户截图里 C17 被三条线穿过的直接原因。

### 21.2 DRC 常见告警的处置

| 告警 | 含义 | 处置 |
|---|---|---|
| `CHECKFLOATPIN` | 引脚悬空 | 对未用脚 `setNoConnect(true)`；注意每次"清场重画"都会清掉 NC，重画后要补 |
| `SHOWDANDLING` | 导线一端悬空 | 删掉该导线组 |
| `NETOBJECTONGRID` | 器件/线端离栅格 | 器件 `update()` 归到 5 单位栅格后 `replace()` 补绑定，再重画该页 |
| `ATTRMATCHCODE` | 器件 `Name`/`partId` 与供应商编号不一致 | `replace()` 刷新属性可解一部分；剩余需在编辑器"器件标准化"面板一键同步（API 改不了 `partId`） |

### 21.3 一个重要副作用

`replace()` 重新绑定器件会**丢失器件原有的部分属性**，但也会**刷新**它们；
换完必须重画该页走线（引脚坐标可能有 0.01 级漂移），并重新跑一遍 `setNoConnect`。

## 22. 人类接入判断与 Review 闸门（强制流程）

图谱/工程文件可能被**人**直接改过（GUI 里加图框、改名、拖器件、手动连线）。
Agent 的批量脚本（整页清场重画、批量 replace、批量 setNoConnect）会**无声覆盖**这些人工成果。
因此每次动工程前必须走下面的闸门，**不允许直接跑脚本覆盖**。

### 22.1 闸门流程

```
1) 取基线     -> hardware/docs/_work/_agent_manifest.json
                 {页名: {sha256, mtime, agent_write_at}}
                 （每次 Agent 成功写入后更新）
2) 比对       -> python hardware/tools/human_check.py
                 逐页比较当前 sha256 与基线：
                   · 一致        -> 纯 Agent 状态，可自由修改
                   · 不一致      -> 【人工改动】必须 Review
3) Review     -> 对每个被改页：
                   a. 读回页面结构（页名/图框/器件数/网络数/文本块）
                   b. 与 Agent 上次写入的快照对照，列出"人改了什么"
                   c. 把结论写进当轮回复，明确"已 Review 的人工改动清单"
4) 基于现状改 -> 人工改动**保留**，Agent 只做**增量**修改：
                   · 增删单个图元（add/remove/update 指定 id）
                   · 不整页删除重画
                   · 不批量 replace 覆盖人放好的器件
5) 收尾       -> 更新 manifest（记录本次 Agent 写入后的 sha256）
```

### 22.2 判定口径

| 情形 | 处置 |
|---|---|
| 页内图框/明细表/页名被改 | 记录，不改；Agent 只补内容 |
| 人挪了器件 | 以人的位置为准，重画该器件相关连线（只动相邻网络） |
| 人加了/删了器件 | 重新导引脚、按人给的位号续用，不重新编号 |
| 人改了网络（连线/标签） | 以人为准；如与网表冲突，先报告冲突再改 |
| 无法判定差异 | **停下来问人**，不猜、不覆盖 |

### 22.3 工具

```
python hardware/tools/human_check.py            # 比对并打印改动页
python hardware/tools/human_check.py --accept   # 把当前状态记为新的基线（Review 通过后）
```

- **禁止**在 `human_check` 报告有改动时直接运行 `route_*.js` 这类"删全页线再重画"的脚本；
- 页面被人工改过时，只能做**目标级**操作（指定 primitiveId 的 add/remove/update）。

## 23. 先问后做（需求不明必须先提问）

工程细节经常只在用户脑子里：连接器引脚定义、电池节序、器件选型偏好、图幅要求、命名规则。
**不清楚就不要猜着改**，先通过 DSH 的 `ask_user_question` 问清楚，再动工。

### 23.1 什么时候必须问

| 情形 | 例子 |
|---|---|
| 连接器引脚定义不明 | J9 四芯电池口：1 号是 B+ 还是 B−？ |
| 电芯/端子顺序不明 | 3S 抽头 B1/B2 与 BMS 的 VC1/VC2 如何对应 |
| 器件选型有多个合理方案 | 充电芯片：IP2368 / BQ25798 / SC8815 |
| 图幅、命名、版本号等交付口径 | A2 还是 A4？页序如何编号？ |
| 发现人工改动但意图不明确 | 人把某网络改了，但不知为何 |

### 23.2 提问规范

1. **一次问 1–3 个**，每题给 2–4 个可选项 + 「其他（请说明）」；
2. 问题里带上**你已经查到的事实**（引脚坐标、当前网络、你的假设），让用户只需确认或纠正；
3. 用户跳过/未答的题，**按"不确定"处理**：不要代替用户假设，改为在回复里标注"待确认"并继续做不受影响的部分；
4. 问完再动工；动工后把结论回写到 `hardware/docs/` 对应文档，形成可追溯记录。

### 23.3 不能问的范围

- 不要问"要不要继续做"这类已经授权的动作；
- 不要问能从工程文件/数据手册查到的数据（先查，查不到再问）；
- 不要把技术决策整包甩给用户：给出你的推荐方案 + 理由，让用户否决而不是从零选。

## 24. 布线器的四个致命细节（P1_BMS 实测）

自动布线时，导线"端点落在引脚上就连通"，这会让**相邻引脚被静默短接**。四条必须做对：

### 24.1 屏蔽"不属于本网络的所有引脚"，**包括 NC 脚**

只屏蔽"别的网络的引脚"不够：**未被任何网络使用的引脚（NC）默认是空白的**，
导线端点落上去照样连通。实测 IP2368 的 `BAT_NUM` 配置线落在相邻的 `VCCIO`/`NC` 脚上，
把三个脚并进同一网络。

```js
// 正确：记录所有引脚格，凡不属于当前网络即视为障碍
self.pin_cells = {self.cell(*geo[k]) for k in geo}
foreign(cell, net) = (cell in pin_cells) && (pin_owner.get(cell) != net)
```

### 24.2 母排不能跨越"同一器件"的引脚列

器件边缘的引脚间距通常只有 10 单位，一条竖直母排会把它们全串起来。
生成汇流排时必须要求 **≥2 个不同器件** 参与：

```python
if len({ref for ref, _ in sel}) < 2: continue
```

### 24.3 标签短桩必须水平、朝器件外侧

竖直短桩会沿着引脚列走，碰到下一个引脚就短接。
方向按"引脚 x 与器件中心 x 比较"决定，不要用符号的 side 字段（QFN 常返回 right 但方向语义不同）。

### 24.4 引脚缓存必须按"当前页名"重建

旧的 `dump_pins_all.js` 把页名/器件 id 硬编码在文件里；页改名后 `getGeometry` 全部失败，
布线拿到空坐标，于是整页乱画。改用 `hardware/tools/dump_all_pins.py`：直接扫 `.esch2`
重建清单，页名与器件位号永远同步。

## 25. 减少中断：不要用杀进程/重启来让编辑器重载文件

调试期间最容易打断用户的做法是 `Stop-Process lceda-pro` 然后重开。它有两个代价：
用户的其它页签/未保存状态会丢；并且**落盘没完成就杀进程会丢改动**（本项目 P2 的 L20 连线就这样丢过一次）。

### 25.1 优先级（从轻到重）

| 级别 | 手段 | 何时用 |
|---|---|---|
| 1 | **纯 API 修改**（`sch_SourcePrimitive*`） | 首选；改完自动落盘，**完全不需要重载** |
| 2 | **`reload_pages.js`**：`closeDocument` + `openDocument` | 只有当你**直接改了 .esch2 文件**（schema/字段修复）才需要，让编辑器从磁盘重读该页 |
| 3 | CLI `lceda-pro session close --destroy` + `open --path` | 需要换工程/换会话时 |
| 4 | `Stop-Process` | **最后手段**，且必须先 `waitForPersistReady` + 校验文件 mtime/hash，并**先告知用户** |

### 25.2 硬规则

1. 能走 API 就别碰文件；碰了文件就用级别 2，不要升级到级别 4；
2. 任何重启前必须：`await sch_SourceDocument.waitForPersistReady(...)` → 记录目标文件 sha256 → 重启后比对；
3. 重启属于**打断用户**：先说明原因并等用户确认（除非是用户自己要求重启，比如"由我布局，你重启"）；
4. 重启后必须自检：`session list` 有 alive 会话、`/targets` 能识别窗口、`/frame` 返回 200，否则观察窗是瞎的。

### 25.3 为什么会累积出这个习惯（教训）

编辑器**每次保存都会丢一部分 ATTR 字段**（rotation/keyVisible/...），导致 `format validate` 反复报错；
当时代码用"改文件 → 重启"来处理，于是每轮都要杀一次进程。正确做法是级别 2，并在一次会话内把
所有页面一起修完、只重载一次。

## 26. PCB 布局（本机实测，2026-12-14）

原理图定了之后，PCB 侧完全是另一套 API。以下全部经 `ARDF-Beacon-HW`（100×90 mm / 2 层 / 171 器件 / 101 网络）实测。

### 26.1 打开与读状态

```js
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
await eda.dmt_EditorControl.openDocument(b.pcb.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(b.pcb.uuid, 30000); // 必须 true
```

- **刚 `open` 完不要立刻读**：`getCurrentProjectInfo()` 可能 `data` 为空，轮询 `data[0].pcb.uuid`。
- `pcb_PrimitiveComponent.getAll()` 返回 171 个对象；用 `getState_Designator()/getState_X()/getState_Y()/getState_Rotation()/getState_PrimitiveLock()/getState_Layer()` 取字段。
- **注意**：`getState_Layer()` 返回对象，直接 JSON 序列化常变成 `{}`；要层号取 `.id`（1=Top，2=Bottom）。
- `getAllPins()` 返回**绝对坐标**的焊盘（`getState_X/Y()`），这是算包围盒、做碰撞检查最可靠的来源；`getState_Pads()` 只有 padNumber/net，没有几何。

### 26.2 板框与板信息

- 板框在 `.epcb2` 里是 `POLY` 记录：`"polyType":"BOARD_OUTLINE"`、`layerId:11`、`path:["R",x,y,w,h,rot,r]`、`locked:true`。本工程 `["R",0,3545,3937.0079,3543.3071,0,78.7402]` 对应 **100×90 mm、R2 mm 圆角**。
- `pcb_PrimitivePolyline.getAll()` 能拿到它（`getState_Layer()==11`），`pcb_PrimitiveLine.getAll()` 拿不到。
- **板框不能用 `pcb_PrimitiveLine.create` 画**；它明确只用于走线。
- `pcb_ManufactureData.getPcbInfoFile()` 导出一份 UTF-8 体检报告：板子尺寸、铜箔层数、元件总数/顶底分布、焊盘（表贴/金属化孔）、网络总数与**未布线数**、过孔、铺铜、挖槽、导线长度。**收尾必读**。
- `pcb_Layer.getAllLayers()` 有，`pcb_Layer.getAll()` 不存在；铜层数用 `getTheNumberOfCopperLayers()`。

### 26.3 移动/换面/锁定

```js
await eda.pcb_PrimitiveComponent.modify(primitiveId, { x: 1000, y: 800, rotation: 90, layer: 2 });
```

- `layer:2` 即翻到背面；`rotation` 0/90/180/270。
- `getState_PrimitiveLock()===true` 的器件是用户锁定的，**任何自动布局/移动脚本必须先过滤**。
- 先在工程**副本**上试跑并导出 PDF 看效果，再动正式工程；用户开着窗口时，`session list` 里的 `origin:"user"` 会话可以被 `invoke` 直接读写（避免文件级冲突），但会实时改用户画面，读操作无妨，写操作要先确认。

### 26.4 走线

```js
const line = await eda.pcb_PrimitiveLine.create(net, layer, x1, y1, x2, y2, width, lock);
```

- `layer` 1/2；`width` 单位 mil，缺省按层默认线宽。
- 与已有图元相交会被**原生分割**，调用 N 次可能得到 N+ 段，几何校验不能只比段数。
- 电源宽度按电流：1 A 用 40–60 mil，3 A 用 80–100 mil（1 oz 外层）；本工程 12 V/1 A 主路取 60 mil。

### 26.5 自动布线（作业模型）

```js
const job = await eda.pcb_Document.startAutoRouting({ layers: [1, 2] });
// -> { jobId: 'autoroute-1' }
const st = await eda.pcb_Document.getAutoJobStatus(job.jobId); // state/progress
```

- **必须轮询到 `completed` 才会提交几何**；`cancelAutoJob` 或外部超时会把已算的走线/过孔全部丢弃。
- 官方推荐 `optimization: ULTRA_FAST` + `engineConfig`；常规引擎在 171 器件/101 网络上进度可能长时间停在 1%，要有心理预期或改极速引擎。
- 自动布线作用于**当前激活 PCB**；没激活会 `DOCUMENT_NOT_ACTIVE`。

### 26.6 DRC 与交付前门禁

| 检查 | 调用 | 合格线 |
|---|---|---|
| DRC 布尔 | `pcb_Drc.check(true,false,false)` | `true` |
| DRC 明细 | `pcb_Drc.checkDetailed(...)` | 逐条定位 |
| 未布线 | `getPcbInfoFile()` 的「未布线」 | 0 |
| 过孔/铺铜 | 同上 | 按设计 |
| 板框 | `zoomToBoardOutline()` 返回 true | true |

### 26.7 本工程踩到的坑

1. **坐标极大 ≠ 板外**：用户可能把器件先摊在画布上做“备料区”（本工程出现过 x=14123、y=-8739 的散件），板框只在 (0,3545)+100×90 区域内；布局第一步是判断哪些在板内、哪些是备料。
2. **封装焊盘尺寸差异大**：TNR6045 电感 6×6 mm、TO-220 约 10.4×4.6 mm，按 0603 的间距排会互相压；排布必须用每个器件的焊盘包围盒，不能统一间距。
3. **用户锁定件**：本工程锁了 OLED1、RF1；脚本移动了 167 件，锁定件保持原位，`moves` 里必须显式排除。
4. **双面板**：电源/BMS 翻到背面后，与正面的 PA/MCU 通过过孔连接；铺铜前先确认背面器件不会把地平面切碎。
