# 嘉立创EDA专业版（LCEDA Pro）× DeepSeek Harness 控制方案勘探与管线设计

- 勘探日期：2026-12-09
- 目标机：Windows x64，客户端 `C:\Program Files (x86)\lceda-pro\lceda-pro.exe`
- 客户端版本：`JLCEDA Pro 4.1.126.e878aa07`（`lceda-pro --help` 头部实测）
- 运行模式：`HALF_OFFLINE`（半离线，`mode query` 实测）
- 参考工程：`C:\Users\Admin\Documents\LCEDA-Pro\projects`（37 个工程，大量 `.eprj2` / `.eprj` / `.eprj2` 备份）
- 结论均基于本机实测；凡未实测只引自客户端自带文档的，文中标注「文档口径」。

---

## 一、结论先行

1. **不需要从零造轮子。** 这个版本的客户端自带三件东西：命令行客户端（CLI）、本地桥接服务（bridge）、MCP 服务器模式。核心能力是 `invoke`——在已打开的编辑器会话里执行一段 JS，直接调用 `eda.*` 扩展 API。原理图、PCB、库、生产资料导出全在这个 API 里。
2. **首选通路不是 MCP，而是「CLI + Skill（+ 可选原生工具插件）」。** 实测内置 MCP 只暴露 3 个元工具（`help` / `discover` / `call`），参数是自由 `object`，返回值是**二次编码的 JSON 文本**，中文还会乱码。它是给 Claude Code / Cursor 这类外部客户端用的兼容层，不是 DSH 内部的最优解。
3. **MCP 仍有明确适用位：** 多客户端共享同一台机器上的 EDA、跨机/远程调用、或需要进程隔离。作为「可选接入层」保留，不做主通路。
4. **两条写路径要分开设计：**
   - **会话内 API 写**（`sch_SourcePrimitiveComponent.add` 等）：快、可即时回读、需要 GUI 进程（可 headless），但**写入是异步落盘**，且画布缓存会失效（实测网表要重开图页才恢复）。
   - **eprj3 文件级写**：纯文本 JSON 记录流，可 Git 化、可离线生成、有 `format validate` 校验闸门，`.eprj3` 还支持与编辑器**双向同步**（文档口径，`open --help` 明确写出）。适合「生成/评审/批量改造」，不适合高频交互。
5. **成功判据不能只看 `ok`。** `invoke` 的 `ok:true` 只代表代码跑完，不代表业务成功；写入成功也不代表可读模型已刷新。管线必须内置「屏障 + 回读 + DRC/网表门禁」。
6. **PCB 侧的自动化程度比预期高：** 自动布局/自动布线是**作业模型**（`startAutoLayout` / `startAutoRouting` + `getAutoJobStatus` / `getAutoJobLog` / `cancelAutoJob`），有命令组（`beginCommandGroup` / `commitCommandGroup` / `rollbackCommandGroup`）可做原子写，DRC 有规则配置、网络类、差分对、等长组，生产资料导出覆盖 Gerber / BOM / 坐标 / PDF / DXF / ODB++ / IPC-2581 / Altium / PADS 等。

---

## 二、勘探：这个客户端到底暴露了什么

### 2.1 三个可编程面

| 面 | 载体 | 能力 | 前置条件 |
|---|---|---|---|
| 命令面 | `lceda-pro <command>` | 会话管理、执行 JS、查 API 文档、校验格式 | 同机、bridge 端口可用 |
| API 面 | `invoke` 里执行的 JS → `eda.*` | 建工程/建图页/放器件/布线/DRC/导出/3D | 已打开会话；画布类还需激活文档 |
| 文件面 | `.eprj` / `.eprj2` / `.eprj3` | 工程数据的持久形态 | eprj2 是 SQLite（禁止直改）；eprj3 是文本 |

另外还有第四个面：**扩展（extension）**。`doc external --session <id>` 能列出「其它扩展注入的上层接口」（`external.*`），`functions` 能列出会话已知扩展索引。也就是说，如果 CLI/`eda` 不够用，可以写一个编辑器内扩展补齐（见路线 D）。

### 2.2 命令面（`lceda-pro --help` 实测）

```
activate   把服务窗口提到前台
open       [--path <工程>] [--headless <bool>]  打开工程/裸编辑器，返回 sessionId
stop       优雅停止服务
doctor     探测端点、回报身份
session/   list | close [--destroy] | abort
mode/      switch | query                   offline / half_offline / online
invoke     --session --code|--code-file [--fn] [--args] [--ext-uuid] [--timeout]
functions  列出会话已知扩展
doc/       api | external | format          渐进式 API/格式文档查询
format/    validate --file [--lenient] [--no-schema] [--max-problems]
--mcp      stdio | http [--host --port --token --cors]
```

几个关键细节（都来自实测的 `--help`）：

- `open --path X.eprj3` 时工程与编辑器**双向同步**：磁盘改动自动重载，编辑器保存自动落盘。这是文件路线能成立的根本。
- `invoke --code` 是**异步函数体**，参数从 `__CLI__.args` 取；源码超长（Windows 命令行 ~32KB）必须走 `--code-file`。
- `invoke` 的 `ok:true` 只表示代码执行了；`--timeout` 到期只是 CLI 放弃等待，**代码不会被中断**（`executionState` 会说明）。
- PowerShell 有个坑：`$x = & lceda-pro --help` 拿不到 stdout，必须 `| Out-String` 或 `Start-Process -RedirectStandardOutput`。裸命令捕获会得到空串。

### 2.3 API 面（`eda` 命名空间）

`doc api` 的类清单非常长（实测一次裸调用的输出直接被工具截断，体量在数百 KB 量级），按前缀分组：

| 前缀 | 域 | 典型类 |
|---|---|---|
| `DMT_` | 文档树 / 工程管理 | `DMT_Project`、`DMT_Schematic`、`DMT_Pcb`、`DMT_Board`、`DMT_EditorControl` |
| `SCH_` | 原理图 & 符号 | `SCH_Document`、`SCH_PrimitiveComponent`、`SCH_PrimitiveWire`、`SCH_Netlist`、`SCH_Drc`、`SCH_ManufactureData` |
| `SCH_Source*` | 原理图**源数据层** | `SCH_SourcePrimitiveComponent`、`SCH_SourcePrimitiveWire`、`SCH_SourceDocument`、`SCH_SourcePin` |
| `PCB_` | PCB & 封装 | `PCB_Document`、`PCB_Primitive*`、`PCB_Net`、`PCB_Drc`、`PCB_Layer`、`PCB_ManufactureData` |
| `LIB_` | 综合库 | `LIB_Device`、`LIB_Symbol`、`LIB_Footprint`、`LIB_LibrariesList` |
| `SYS_` | 系统 | `SYS_FileManager`、`SYS_FormatConversion`、`SYS_Help`、`SYS_Storage`、`SYS_WebSocket` |
| `PNL_` | 面板 / 拼板 | `PNL_Document` |

**最重要的一条设计约定**（`doc api` 的 `sourceApiConvention` 与各方法 remarks 明确写出、并已实测）：

> Source 系列接口**直接操作工程源数据，不需要前端打开对应图页**，但它是**强制异步落盘**的：返回不代表已落盘、也不代表读模型已刷新；紧接着读网表/DRC 可能拿到旧数据（实测甚至会拿到空串）。

而画布层（`PCB_PrimitiveComponent.getAll`、`pcb_Drc.check`、区域查询、飞线）必须先 `openDocument` + `waitForDocumentReady`，否则报「指定的主题消息在对应的画布内没有相关订阅」。**这是整个管线最容易踩的两类坑**，实测都已复现。

### 2.4 文件面

| 格式 | 本质 | 能不能直改 | 适用 |
|---|---|---|---|
| `.eprj` | V2 SQLite | 否（V3 客户端会自动升级） | 存量 |
| `.eprj2` | V3 SQLite | **文档明确「请勿越过客户端直接修改」** | 存量、客户端默认 |
| `.eprj3` | 文件夹 + 文本记录流 | **可以**，且有官方 `format validate` | 新工程、Git、AI 生成 |
| `.epro2` | zip 归档 | 解包后同 eprj3 | 交换 |

`.eprj3` 结构（实测新建工程后落盘的真实结构）：

```
<friendlyName>/
├── <friendlyName>.eprj3        # 工程索引 JSON（name/content/boards/format:"folder"…）
├── eprj3-intro.md              # 客户端自动写入的格式说明
├── sch/<原理图名>/
│   ├── <图页名>.esch2          # 原理图图页源码
│   ├── <原理图名>.ecfg         # 设计规则/配置
│   └── <原理图名>.evar         # 装配变量
├── pcb/<PCB名>.epcb2
└── panel/<面板名>.epan2
```

记录语法（`easyeda-format.md` + `doc format` 口径）：

```
{"type":"DOCHEAD","ticket":1,"id":"..."}||{...}|
{"type":"COMPONENT","ticket":2,"id":"e1"}||{...}|
```

- 每行 = 外壳 `{type,ticket,id}` + `||` + 载荷 JSON + `|` + LF（**不是 CRLF**）。
- 同 `type`+`id` 保留 `ticket` 更大者；删除是把载荷写成 `""`。
- 单位：原理图域 `0.01 inch`（10 mil），PCB 域 `mil`；角度逆时针为正。
- eprj3 本地文件才有的 `YAxisDirection: "up"`：**只有原理图族**需要把 y 取反并打标，PCB/封装整段透传。
- id 形态不止 16 位 hex：还有固定单例（`CANVAS` / `BOARD` / `POURED` 前缀等）、键式（`["NET","GND"]`）、复合（父 id + 局部 id）。
- **生命周期耦合**：`COMPONENT` 必须与它的 `ATTR` 同生共死（PCB 侧还要带 `PAD_NET`）；`WIRE` 与 `LINE`；`POUR` 与 `POURED`。只删一半 = 悬空引用。
- `format validate --file` 是官方闸门：查结构、JSON、文档头、必填字段、跨原子引用、分组；写文件后、打开前跑一次。

### 2.5 实测基线

用 `XT30 POE Adaptor.eprj2` 的**副本**做端到端实测（headless，不弹窗）：

| 动作 | 结果 | 耗时 |
|---|---|---|
| `open --headless true` 打开工程 | `ok`，返回 sessionId | 655 ms |
| `getCurrentProjectInfo` | 工程/图页/PCB 树完整 | 7 ms |
| `openDocument`(图页) + `waitForDocumentReady` | `ready:true` | 数百 ms |
| `sch_Netlist.getNetlist('JLCEDA')` | 31,262 字节 JSON，9 个器件 | 108 ms |
| `openDocument`(PCB) + ready | `ready:true` | 数百 ms |
| `pcb_PrimitiveComponent.getAll()` | 9 个器件（C1/CN1/D1/D2/F1/LED1/R1/RJ1/RJ2） | — |
| `pcb_Net.getAllNetsName()` | 8 个网络 | — |
| `pcb_Drc.check(true,false,false)` | `passed:true` | 3,025 ms |
| 整个 invoke（上面全部） | `ok:true` | 9,941 ms |

写入实测（同一个副本）：

| 动作 | 结果 |
|---|---|
| `lib_Device.searchByProperties({supplierId:'C1523'})` | 201 ms 命中 `0402B102K500NT` |
| `sch_SourcePrimitiveComponent.add(...)` | `ok:true`，`{primitiveId:"228208003c9bb754", designator:"C2"}` |
| 写入后立即 `getNetlist` | **返回空串**（缓存被作废） |
| `sch_Document.waitForAllDocsConsistent({timeoutMs:30000})` | `ok:true`、40 ms，**但网表仍为空** |
| `remove` 该器件 + **重开图页** 后再读 | 网表恢复：31,262 字节 / 9 器件 |

> 结论：**写后读网表/DRC 必须「等一致性屏障 + 必要时重开文档」**；不能把「读不到」当成「写失败」，也不能把「读到旧值」当成「写成功」。验证写入优先用 Source 的 `get` / `getGeometry`。

---

## 三、五条路线

### 路线 A：CLI `invoke`（子进程，最薄）

```
DSH(pwsh) → lceda-pro invoke --session <id> --code-file script.js → bridge → 编辑器 JS → eda.*
```

- **优点**：零安装、零依赖、能力=API 全集、每次调用天然隔离、可 headless、可脚本化。
- **缺点**：无类型约束（参数全靠 JS 自己校验）、会话生命周期要自己管、大输出需要自己裁剪、每步一次进程启动（实测 0–300 ms，可接受）。
- **适合**：现在就干、探索期、一次性任务、CI 式批处理。

### 路线 B：MCP 服务器

```
DSH mcp-client ←→ lceda-pro --mcp stdio|http ←→ bridge ←→ 编辑器
```

- **优点**：标准协议、多客户端复用（Claude Code / Cursor / 别的 agent 同时用）、可远程（HTTP + token）、进程隔离。
- **缺点**：见第四节实测——只有 3 个元工具、无类型、二次编码、中文乱码、多一跳。
- **适合**：跨客户端/跨机共享；不适合作为 DSH 的单机主通路。

### 路线 C：eprj3 文件级

```
生成/改写 .esch2 .epcb2 → lceda-pro format validate --file → open（双向同步）→ 编辑器里看/继续
```

- **优点**：完全离线（不需要 GUI 就能生成）、可 diff/可 Git/可 review、确定性高、有官方校验器、适合「批量生成 + 人工复核」。
- **缺点**：要自己实现格式编码（id 生成、成组、单位、Y 轴翻转、ticket），错一个字段就是整文件打不开；不适合增量交互（每次全量重写）。
- **适合**：模板化工程、批量改造、评审/审计、AI 生成初稿。

### 路线 D：编辑器内扩展（`external.*`）

- **优点**：能拿到 UI 级能力（面板、菜单、事件、右键菜单、快捷键），可以给人类做操作入口。
- **缺点**：要写扩展包、要加载、调试成本高；`external` 由扩展注册，随加载/卸载动态变化。
- **适合**：需要人机共用入口、需要监听编辑器事件、需要自定义面板时。

### 路线 E：UI 自动化（UIAutomation / 键鼠）

- **定位**：**兜底**。只在 CLI/API 明确没有的能力上考虑（例如某些只能在对话框里点的设置）。
- **缺点**：脆弱、不可复现、依赖焦点与 DPI、会打断用户。**不建议进入主管线。**

### 对比

| 维度 | A CLI | B MCP | C eprj3 文件 | D 扩展 | E UI |
|---|---|---|---|---|---|
| 能力覆盖 | 全 | 全（透过 call） | 仅数据 | 全 + UI | 仅可见 UI |
| 需要 GUI 进程 | 是（可 headless） | 是 | 否 | 是 | 是 |
| 类型安全 | 无（JS） | 无（自由 object） | 有（validate） | 有（TS） | 无 |
| 确定/可复现 | 中 | 中 | 高 | 中 | 低 |
| 首日可用 | ✅ | 需配置 | 需实现编码 | 需开发扩展 | 需写脚本 |
| 适合 DSH 主通路 | ✅ | ⚠️ | ✅（生成侧） | ⚠️ | ❌ |

---

## 四、MCP 该不该上：实测与判断

### 4.1 实测：MCP 只有 3 个元工具

`lceda-pro --mcp http --port 3031` → `initialize` 正常（协议 `2025-06-18`，serverInfo `JLCEDA Pro 4.1.126`）。`tools/list` 返回**恰好 3 个**：

| 工具 | 入参 | 作用 |
|---|---|---|
| `lceda-pro.help` | `{path?}` | 返回命令树 |
| `lceda-pro.discover` | `{query, limit?}` | 关键词搜命令 |
| `lceda-pro.call` | `{path, input: object}` | 执行命令（`open` / `invoke` / `session.list` / `doc.api`…） |

这说明它是 **mcli 式元工具封装**：不是把 EDA 能力逐个映射成 typed tool，而是把 CLI 包了一层。`invoke` 也能走通：

```json
{"path":"invoke","input":{"session":"<id>","code":"... return ..."}}
→ {"ok":true,"path":"invoke","data":["P1"]}
```

### 4.2 收益 vs 代价

**收益**
- 一个标准协议，任何 MCP 客户端（Claude Code、Cursor、其他 agent）都能直接挂上，不用为每个客户端写适配。
- 传输可选 stdio / HTTP，HTTP 可加 `--token`、`--cors`，具备「远程/多机」的可能性。
- 进程隔离：MCP 进程挂了不影响 agent 主进程。

**代价（实测/结构性）**
1. **没有 schema。** `call` 的 `input` 是 `additionalProperties:true` 的自由对象——模型不知道 `invoke` 要 `session` + `code`，必须先 `help` / `discover`。等于把类型检查从「调用前」推到「调用后」。
2. **二次编码。** 结果是 `content[].text` 里再塞一段 JSON 字符串，任何解析都要多一层；大输出（比如 `doc api` 全量）会直接爆上下文。
3. **编码缺陷。** 实测 `session.list` 的标题经 MCP HTTP 返回变成 `åç«...`（UTF-8 被按 Latin-1 解），CLI 直连正常。中文工程名/图页名会受影响。
4. **多一跳。** 每个业务动作 = MCP 帧 + HTTP + CLI 解析 + bridge + 编辑器；而 CLI 直连只有后两段。
5. **生命周期不在协议里。** `open` 返回的 sessionId 要模型自己记住、自己 `close`；MCP 没有「会话」概念，模型忘了关就堆窗口。
6. **无法携带业务护栏。** 「Source 写后要等屏障」「画布 API 先开文档」「禁止 remove+add 改器件」这类领域规则，元工具层没有地方表达，只能塞进 prompt/skill。

### 4.3 判断

| 场景 | 建议 |
|---|---|
| 单机、只给 DSH 用 | **不用 MCP**。CLI + Skill 更短、更可控 |
| 需要给 Claude Code / Cursor 同时用 | 用 MCP（stdio 给本机，http 给远端） |
| 需要跨机器/远程驱动 | 用 MCP HTTP + token |
| 需要严格类型/原子会话/产物管理 | **写 DSH 原生工具插件**，不要 MCP |
| 只想今天就能跑 | CLI + Skill，零配置 |

**一句话：MCP 在这里是「对外接口」，不是「对内最优路径」。** 建议把它作为 P2 的兼容层，主通路走 CLI + Skill（+ P1 的原生工具插件）。

---

## 五、推荐架构

```
┌───────────────────────────────────────────────────────────┐
│ L3 任务层：workflow / 脚本 / 人工复核                        │
│    「按模板生成工程」「改板→DRC→导出」「批量重命名网络」        │
├───────────────────────────────────────────────────────────┤
│ L2 领域知识：Skill（lceda-eda）                              │
│    Source 优先 / 屏障时序 / 单位与坐标 / id 形态 / 门禁规则    │
├───────────────────────────────────────────────────────────┤
│ L1 工具层（三选一或组合）                                     │
│    R1 pwsh + CLI（今天）                                      │
│    R2 原生插件工具：eda_open / eda_invoke / eda_doc / ...      │
│    R3 MCP bundle（可选，兼容外部客户端）                       │
├───────────────────────────────────────────────────────────┤
│ L0 传输层：lceda-pro CLI ←→ 本地 bridge ←→ 编辑器（可 headless）│
└───────────────────────────────────────────────────────────┘
```

### 5.1 Toolcall 构造路线（三条，按投入排序）

**R1：pwsh + CLI（零安装，立即可用）**

```
pwsh: & 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe' invoke --session <id> --code-file <path> | Out-String
```

要点：
- 用 `--code-file` 而不是 `--code`（避开 Windows 32KB 命令行限制与转义地狱）。
- 一定要 `| Out-String`，否则 PowerShell 抓不到 stdout。
- 脚本**自己**抛错/返回业务判据（`ok` 不可信）。
- 输出在脚本里裁剪（只返回计数、id、路径），别把 31KB 网表原样吐回上下文。

**R2：DSH 原生工具插件（推荐的中期形态）**

注册 5–7 个 typed 工具，内部 `execFile` 调 CLI，管好会话与产物：

| 工具 | 入参（schema 约束） | 返回 |
|---|---|---|
| `eda_session_open` | `{path, headless?}` | `{sessionId, path}` |
| `eda_session_list` / `_close` | `{sessionId}` | 会话表 |
| `eda_invoke` | `{sessionId, code?, codeFile?, timeoutMs?, expect?}` | 裁剪后的 `{ok, value, error}` |
| `eda_doc` | `{kind: api\|format\|external, className?, methodName?, search?}` | 类/方法/字段摘要 |
| `eda_format_validate` | `{file, lenient?}` | `{ok, problems[]}` |
| `eda_export` | `{sessionId, kind, outDir}` | 产物绝对路径数组 |

价值在于：参数在**调用前**就被约束；会话由插件持有（不会忘关）；输出统一裁剪；错误码可映射成可读提示；可以把「写后屏障」做成 `eda_invoke` 的默认后处理。

**R3：MCP bundle（配置即可，用于兼容）**

DSH 侧是一个**纯配置 bundle**（无 Host/Client 代码），插入已安装的 `@deepseek-ai/dsh-mcp-client`：

```yaml
# cordis.patch.yml
- insert:
    - id: lceda-mcp
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: lceda
        transport: stdio
        command: 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
        args: ['--mcp', 'stdio']
        failOnStartupError: true
```

装好后工具名形如 `mcp__lceda__lceda-pro.call`。HTTP 变体把 `transport` 换成 `streamable-http`、给 `url` 即可（`http://127.0.0.1:3030/`）。

### 5.2 Skill 该写什么

Skill 不是「API 手册」，而是**防止模型犯已知错误的操作规程**。必须包含：

1. 先 `--help` / `doc --class-name` 发现，**不要凭记忆写签名**；`doc api` 裸调会爆（>200KB），必须带 `--class-name` 或 `--search`。
2. 会话纪律：一任务一会话、`open --headless true`、结束 `session close --session <id> --destroy`；不要动用户自己开的窗口。
3. **Source 优先**：能不用画布 API 就不用；用画布 API 前必须 `openDocument` + `waitForDocumentReady`。
4. **写后时序**：写 Source → `waitForAllDocsConsistent` → 读网表/DRC 前**重开文档**（实测必要）。
5. 单位与坐标：原理图 10 mil、PCB mil；eprj3 原理图 y 取反；不要混。
6. 身份保护：改器件用 `update` / `replace`，**禁止 `remove` + `add`**（`Unique ID` 会变，PCB 关联断）。
7. 成组写：`sch_Document` / `pcb_Document` 的命令组，或 Source 的成组约束（COMPONENT+ATTR+PAD_NET）。
8. 门禁：`format validate` → 网表 diff → DRC 通过 → 产物存在，四道闸门。
9. 危险动作白名单：下单（`placePcbOrder` 等）、删工程、`session abort` 必须人工确认。

---

## 六、原理图控制管线

### 6.1 状态机

```
S0 预检   doctor → mode query → 版本记录
S1 会话   session open(--headless) → sessionId
S2 读树   getCurrentProjectInfo → projectId / schematicName / pageName / pcbUuid
S3 作业   (A) Source API 写   或   (B) eprj3 文件生成 + validate
S4 屏障   waitForAllDocsConsistent / waitForPersistReady
S5 校验   网表 diff / 原理图 DRC / 重叠检查
S6 落盘   save / 文件落盘确认
S7 收尾   session close → 产物清单
```

### 6.2 关键时序（实测出来的三条硬规则）

1. **写后不能立刻读网表。** 写完 `getNetlist` 返回 `""`；`waitForAllDocsConsistent` 返回 `ok:true` 也不够；**重开图页**（`closeDocument` → `openDocument` → `waitForDocumentReady`）之后才恢复 31,262 字节。
2. **画布 API 必须先激活文档。** 未打开 PCB 时 `pcb_PrimitiveComponent.getAll()` 抛 `Cannot read properties of null`，`pcb_Drc` 抛「画布内没有相关订阅」。
3. **库解析依赖在线后端。** 半离线/离线模式下 `lib_Device.searchByProperties` 可能退化或抛 `DOCUMENT_NOT_READY` / `INTERNAL_ERROR`；生成侧应优先用**工程库**（`getByLcscIds` 命中的已缓存器件）而不是每次联网搜。

### 6.3 Source vs Canvas 分工

| 任务 | 用哪层 | 理由 |
|---|---|---|
| 放/改/删器件、连线、网络标签、No-Connect | Source | 不需要开图页，快 |
| 读器件几何（引脚位置、包围盒） | `LIB_Symbol.getGeometry` / `SCH_SourcePin.getGeometry` | 放置锚点不等于中心，必须算 |
| 读网表 | `SCH_Netlist.getNetlist('JLCEDA')` | 返回 JSON（`components[].pins`），无顶层 `nets` |
| 按网络分组的文本网表 | 同上传 `'Protel2'` | 字段集合不同，不能混解析 |
| 区域查询 / 重叠检查 / 渲染截图 | Canvas | 依赖画布 |
| 自动布局 / 自动布线（原理图） | `SCH_Document.autoLayout/autoRouting` | beta，需图页打开 |

### 6.4 代码骨架（全部为实测跑通的形态）

```js
// 读：工程树 + 网表 + PCB 概览（--code-file 传入，超时 180s）
const out = {};
const info = await eda.dmt_Project.getCurrentProjectInfo();
const board = info.data[0];
const page = board.schematic.page[0];

const tab = await eda.dmt_EditorControl.openDocument(page.uuid);
const ready = await eda.dmt_EditorControl.waitForDocumentReady(page.uuid, 20000);
const netlist = await eda.sch_Netlist.getNetlist('JLCEDA');   // JSON 字符串
const n = JSON.parse(netlist || '{}');
out.sch = { ready, components: Object.keys(n.components || {}).length };

await eda.dmt_EditorControl.openDocument(board.pcb.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(board.pcb.uuid, 20000);
const comps = await eda.pcb_PrimitiveComponent.getAll();
const passed = await eda.pcb_Drc.check(true, false, false);
out.pcb = { components: comps.length, drcPassed: passed };
return out;
```

```js
// 写：放一个器件（Source 层，不需要打开图页）
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0], p = b.schematic.page[0];
const [dev] = await eda.lib_Device.searchByProperties({ supplierId: 'C1523' }, undefined, undefined, undefined, 1, 1);
const res = await eda.sch_SourcePrimitiveComponent.add({
  projectId: info.uuid, schematicName: b.schematic.name, pageName: p.name,
  libraryUuid: dev.libraryUuid, name: dev.name, x: 120, y: 120, rotation: 0, mirror: false
});
if (!res.ok) throw new Error(JSON.stringify(res.error));   // ok:true 只是「跑完了」
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 });
return res.value;   // { primitiveId, designator }
```

> 注意：`add` 的 `properties` 里出现 `Symbol` / `Device` / `Unique ID` 等保留键会被**整次拒绝**（`PARAM_INVALID`），`get` 回来要回传时先剔除。

### 6.5 验收（建议做成可回归的 golden task）

- 网表 diff：器件数、位号集合、关键网络引脚集合 == 期望。
- `sch_Drc` 无新增违规（若可用）。
- 每个器件都有网络（无「孤立器件」）且未用引脚显式 No-Connect（这是客户端文档自己给 AI 的绘图约定）。
- eprj3 路线额外要求：`format validate` 零 ERROR。

---

## 七、Layout（PCB）控制管线

### 7.1 状态机

```
P0 前提   原理图网表稳定、原理图 DRC 清零
P1 打开   openDocument(pcbUuid) + waitForDocumentReady
P2 同步   PCB_Document.importChanges()           # 原理图 → PCB
P3 结构   板框（POLY BOARD_OUTLINE）/ 层叠 / 拼板(PANELIZE)
P4 布局   PrimitiveComponent.modify 定位 | startAutoLayout(作业) + getAutoJobStatus
P5 规则   NetClass / 差分对 / 等长组 / DRC 规则配置（布线前）
P6 布线   startAutoRouting(作业) | autoRouting | fanout；命令组包一次事务
P7 铜皮   POUR + POURED 成组；泪滴随宿主联动
P8 校验   pcb_Drc.check(true,false,false) 门禁；checkDetailed 定位
P9 导出   Gerber / BOM / 坐标 / PDF / DXF / ODB++ / IPC-2581 …
P10 收尾  save → close
```

### 7.2 为什么「规则先行」

`PCB_Drc` 不只是检查器，它是规则数据面：`getAllRuleConfigurations` / `saveRuleConfiguration` / `getNetRules` / `overwriteNetRules` / `createNetClass` / `createDifferentialPair` / `createEqualLengthNetGroup`。自动布线会读这些规则（线宽、间距、差分、等长），**先写规则再布线**，否则布完再改规则要重布。

### 7.3 作业模型（自动布局/布线）

自动布局布线是长任务，用作业模型而不是同步调用：

```
beginCommandGroup → startAutoLayout/startAutoRouting → 轮询 getAutoJobStatus
→ getAutoJobLog（失败时）→ commitCommandGroup / rollbackCommandGroup / cancelAutoJob
```

要点：`getAutoJobStatus` 有进度与状态；`cancelAutoJob` 可中断；一次作业包在一个命令组里，失败可整体回滚/撤销（`undoLastCommandGroup` / `redoLastCommandGroup`）。实测 DRC 一次 3 秒量级，自动布线可能分钟级，务必用后台作业 + 进度回报。

### 7.4 导出矩阵（`PCB_ManufactureData` / `SCH_ManufactureData`）

| 类别 | 方法 |
|---|---|
| 制板 | `getGerberFile`、`getIpc2581CFile`、`getOpenDatabaseDoublePlusFile`、`getDxfFile`、`getPdfFile` |
| 贴片 | `getBomFile`、`getPickAndPlaceFile`、`getInteractiveBomFile`、`getTestPointFile` |
| 交接 | `getAltiumDesignerFile`、`getPadsFile`、`getNetlistFile`、`getDsnFile`、`getAutoRouteJsonFile`、`getIdxFile` |
| 3D | `get3DFile`、`get3DShellFile`、`get3DShellOrderUrl` |
| 下单 | `placePcbOrder`、`placeSmtComponentsOrder`、`getPcbOrderUrl` ⚠️ 涉及真实交易，必须人工确认 |

### 7.5 原子性与「改板安全」

- 多步写用 `beginCommandGroup` / `commitCommandGroup`；失败 `rollbackCommandGroup`。
- 改器件用 `PCB_PrimitiveComponent.modify`，**不要 delete+create**（焊盘网络映射 `PAD_NET` 会断）。
- 覆铜：`POUR` 与它的 `POURED` 必须成对增删；泪滴 `TEARDROP` 被宿主删除时会被编辑器自动清理，批量删除要先解 `refs`。
- 在**副本**上跑完整流程，验收通过后再落到用户工程（或 eprj3 + Git 分支）。

---

## 八、风险登记簿

| # | 风险 | 影响 | 处置 |
|---|---|---|---|
| R1 | CLI/API 随版本演进（文档自己写了「以帮助输出为准」） | 脚本静默失效 | 版本写进 skill；升级后跑 smoke test；关键签名用 `doc api` 现场校验 |
| R2 | `invoke` 的 `ok:true` ≠ 业务成功 | 假成功 | 脚本内 `throw` / 返回业务判据；工具层做 expect 校验 |
| R3 | Source 写异步落盘 + 读模型滞后 | 读到空/旧值 | 屏障 + 重开文档 + 以 Source `get` 为准 |
| R4 | 画布 API 未开文档 | 报错/挂起 | `openDocument` + `waitForDocumentReady` 强制前置 |
| R5 | `Unique ID` 丢失（remove+add） | PCB 关联断 | 用 `update` / `replace`；skill 明文禁止 |
| R6 | 直接改 `.eprj2` | 工程损坏 | 只走客户端；改造用 `.eprj3` |
| R7 | eprj3 手写错字段 | 打不开 | `format validate` 闸门 + 小步提交 |
| R8 | 半离线/离线模式库搜索退化 | 器件解析失败 | 优先工程库/已缓存器件；失败降级为人工指定 |
| R9 | 会话/窗口泄漏 | 进程堆积 | 一任务一会话 + `session close --destroy`；插件层持有会话 |
| R10 | 误触下单/删除 | 真实损失 | 危险动作白名单 + 人工确认；只读模式下禁止 |
| R11 | MCP HTTP 无鉴权（默认 127.0.0.1） | 本机其它进程可调 | 需要时加 `--token`；不要绑 0.0.0.0 |
| R12 | 中文经 MCP 乱码 | 工程名/位号错乱 | 走 CLI 直连；MCP 只做英文路径场景 |
| R13 | 并发同一工程 | 写冲突 | 单写者锁；eprj3 用 Git 分支隔离 |

---

## 九、落地路线图

**P0（今天，0 依赖）**
- 落 `lceda-eda` skill：发现纪律 + 会话管理 + Source 优先 + 屏障规则 + 门禁。
- 用 CLI 直连在**副本**上跑通「读树 → 网表 → DRC → 导出 BOM」。
- 建 3 个 golden task（小工程）做回归。

**P1（1 周，体验）**
- 原生工具插件：`eda_session_*` / `eda_invoke` / `eda_doc` / `eda_format_validate` / `eda_export`。
- 输出裁剪、错误码映射、会话自动回收、写后屏障默认化。
- 后台作业支持（自动布线长任务 + 进度）。

**P2（2–4 周，工程化）**
- eprj3 生成器：模板 → `.esch2`/`.epcb2` → `format validate` → `open` 双向同步。
- Layout 自动化：规则先行 → 作业模型 → DRC 门禁 → 产物校验。
- 产物归档与报告（BOM diff、DRC 报告、Gerber 清单）。

**P3（可选）**
- MCP bundle 兼容层（给其它客户端）。
- 编辑器内扩展（人机共用入口、事件驱动）。

**验收标准（示例）**
- 同一输入两次生成，网表 diff 为空；DRC 通过；`format validate` 零 ERROR；产物文件存在且非空；全程无人值守、无残留会话。

---

## 附录 A：实测命令摘录

```powershell
$exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'

& $exe --help | Out-String                      # 版本 + 命令表
& $exe doctor | Out-String                      # {"endpoint":"JLCEDAProf684b1a0","connected":false}
& $exe mode query | Out-String                  # HALF_OFFLINE
& $exe open --path 'C:/.../xt30.eprj2' --headless true | Out-String
& $exe session list | Out-String
& $exe invoke --session <id> --code-file .\probe2.js --timeout 180000 | Out-String
& $exe doc api --class-name PCB_ManufactureData | Out-String
& $exe format validate --file .\page.esch2 | Out-String
& $exe session close --session <id> --destroy | Out-String
& $exe stop | Out-String
```

MCP（HTTP）探测：

```powershell
Start-Process $exe -ArgumentList '--mcp','http','--port','3031' -WindowStyle Hidden
# POST {"jsonrpc":"2.0","id":1,"method":"initialize",...}
# POST {"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}
# → 3 tools: lceda-pro.help / .discover / .call
```

## 附录 B：本机参考文档

- `C:\Program Files (x86)\lceda-pro\docs\cli-for-ai.md`（面向 AI 的 CLI 规程）
- `C:\Program Files (x86)\lceda-pro\docs\easyeda-cli.md`（CLI 概念 / MCP）
- `C:\Program Files (x86)\lceda-pro\docs\easyeda-format.md`（V3 格式要点）
- 运行时权威：`lceda-pro doc api|format|external`、`lceda-pro <cmd> --help`
- 在线：`https://prodocs.lceda.cn/api/reference/pro-api.html`、`https://github.com/easyeda/easyeda-format-skill`

## 附录 C：已落地产物（2026-12-09 追加）

| 产物 | 位置 | 状态 |
|---|---|---|
| `lceda-eda` skill（含自迭代协议） | `~/.dsh/skills/lceda-eda/`（源：`skill-draft/lceda-eda/`） | ✅ 已安装，catalog 已识别 |
| 人类绘图惯例 PLAYBOOK | `skill-draft/lceda-eda/PLAYBOOK.md` | ✅ 6 工程语料归纳 |
| 规则库 / 观察轨迹 | `rules.json`（2 条已提升）、`observations.jsonl`（12 条） | ✅ |
| 自迭代工具 | `tools/obs.py`（add/report/promote）、`tools/sync.ps1`（push/pull/diff） | ✅ 已验证 |
| 观察窗（P0 仪表盘） | `viewer/`（`server.mjs` + `index.html` + 两个 capture 脚本） | ✅ 截图 144KB 实测通过 |
| 可视化设计（含 DSH 面板方案） | `VISUALIZATION.md` | ✅ 设计完成，P1 待实现 |
| 语料采样数据 | `corpus-survey.jsonl`、`probes/survey.js`、`probes/analyze.py` | ✅ 12 工程采样（6 可用） |

