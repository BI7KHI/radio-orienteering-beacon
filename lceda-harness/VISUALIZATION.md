# 可视化与人工协作：LCEDA 观察窗设计

目标：让 Agent 驱动 EDA 的过程**可见、可停、可纠**——像 browser-skill 那样在 DSH 里有一个能看现场、能插话、能接管的面板。

---

## 1. 为什么可行（实测能力）

| 能力 | API | 实测 |
|---|---|---|
| 抓画布截图 | `dmt_EditorControl.getCurrentRenderedAreaImage(tabId?)` → Blob | ✅ 返回 PNG Blob |
| 截图落盘 | `sys_FileSystem.saveFileToFileSystem(uri, blob)` | ✅ 需 `--ext-uuid eda`；CLI 打开的窗口可绕过路径白名单 |
| 缩放到位 | `dmt_EditorControl.zoomToAllPrimitives()` / `zoomToBoardOutline()` | ✅ 不缩放时截图为**全白** |
| 定位到元素 | `pcb_Document.navigateToCoordinates` / `zoomToRegion`的 | ✅（文档口径） |
| 会话/工程信息 | `dmt_Project.getCurrentProjectInfo` / `session list` | ✅ |

实测数字（headless，XT30 工程）：
- 首次截图 **9.7 s**（含 open + ready），空截图 10.7 KB / 内容截图 **144 KB**（1109×879）。
- 必须 `zoomToAllPrimitives` + **等 2.5 s** 再截，否则拿到白图。
- 后续抓图约 **3–6 s**（文档已打开时）。

> 结论：**headless 也能出真图**，不必弹窗打扰用户；需要人接手时再 `activate` 把窗口提到前台。

---

## 2. 三层结构

```
┌────────────────────────────────────────────────────────────┐
│ L2 呈现                                                     │
│   P0 本机仪表盘 http://127.0.0.1:7799（已实现，浏览器窗口）     │
│   P1 DSH 侧栏面板（client plugin，复用同一 HTTP 桥）           │
├────────────────────────────────────────────────────────────┤
│ L1 本地桥 viewer/server.mjs                                  │
│   GET /state   GET /shot.png   POST /control   POST /note     │
│   POST /state（Agent 推进度）  POST /capture（强制抓图）        │
├────────────────────────────────────────────────────────────┤
│ L0 采集 capture.js / capture_pcb.js                          │
│   lceda-pro invoke --code-file capture.js --ext-uuid eda     │
│   → getCurrentRenderedAreaImage → saveFileToFileSystem        │
└────────────────────────────────────────────────────────────┘
```

**为什么用本地 HTTP 桥而不是插件内直连**：
- 采集要跑 CLI 子进程 + 等 3–15 s，放主进程会卡 UI；独立 Node 服务可单飞、可缓存、可被多个前端（浏览器/面板）共享。
- 前端只做轮询，不需要知道 CLI 细节；换成 DSH 面板时零改动。
- 进程权限最小：桥只读 `shots/`、只写 `state.json`/`control.jsonl`。

---

## 3. 交互协议

### 3.1 状态（Agent → 人）

`POST /state`

```json
{
  "project": "XT30 POE Adaptor",
  "stage": "layout/place",
  "status": "running",           // running | paused | waiting-approval | done | error
  "stages": [{"name": "open", "status": "done"}, {"name": "place", "status": "active"}],
  "log": ["netlist 31262B / 9 comps", "DRC passed"]
}
```

约定：**每个 stage 开始与结束各推一次**，`status` 进入 `waiting-approval` 表示「等你点头」。

### 3.2 控制（人 → Agent）

`POST /control`，Agent 用 `GET /control?since=<lastId>` 增量取：

| action | 语义 | Agent 应做 |
|---|---|---|
| `pause` | 暂停 | 在当前 stage 边界停下，轮询控制队列 |
| `resume` | 继续 | 恢复 |
| `step` | 单步 | 只跑下一个 stage 再停 |
| `approve` | 通过 | 放行审批门（DRC 例外/导出/下单） |
| `reject` | 驳回 | 回退到上一 stage 或改参数重来 |
| `abort` | 中止 | 回滚命令组、关会话 |
| `note` | 文字批注 | 当作新指令处理 |

**关键设计**：控制动作**不直接操作 EDA**，只写队列；由 Agent 在 stage 边界执行。这样人永远不会和 Agent 同时改同一份数据（避免写冲突），也保证所有改动都经过同一套校验。

### 3.3 批注（人 → Agent，带位置）

`POST /note {text, x, y}` —— x/y 是**截图上的像素坐标**。
- P0：Agent 读文字 + 坐标，自行定位（日志里带 `@(x,y)`）。
- P1：截图时同时记录 `zoom/pan` 与文档 UUID，用 `pcb_Document.convertDataOriginToCanvasOrigin` / 视口参数把像素坐标换算成 EDA 数据坐标，批注直接变成 `navigateToCoordinates` 的输入。

---

## 4. 人工介入的三个场景

| 场景 | 面板动作 | Agent 行为 |
|---|---|---|
| **巡检**：人看着布局觉得不对 | 点截图任意位置 → 写批注 | 下一 stage 读到批注，定位/修改，并在日志回显「已处理批注 #n」 |
| **审批**：DRC 有违规但可接受、或要下单 | `approve` / `reject` | 停在 `waiting-approval`，收到结果才继续；reject 则回退 |
| **接管**：人想亲手改 | `pause` + 提示「打开窗口」 | Agent `activate` 把 EDA 窗口提到前台并让出控制；人改完后 Agent 用 `session list` 重新读盘（eprj3 自动同步）/ 重新抓图确认 |

接管是这套东西最有价值的部分：**Agent 不该和人在同一时间写同一份工程**。暂停 → 让出 → 人改 → 重读 → 继续。

---

## 5. DSH 侧栏面板（已实现：`dsh-plugin/`）

### 5.1 落地形态

- **Host 插件** `dsh-plugin/index.js`：激活时探测 `http://127.0.0.1:7799/state`，不健康就拉起 `viewer/server.mjs`（用 `ELECTRON_RUN_AS_NODE` 借 DSH 的 Electron 当 node）；插件卸载时杀子进程。
- **Client 插件** `dsh-plugin/client.js`（`window.__ModuleLoader__.load` 格式，无需构建）：
  - `ctx.sidebarRightTabs.register({ id, kind:'lceda', title, guide:[{ order:65, title, description, icon }] })` —— 注册 tab 类型 + 开始页卡片；
  - `ctx.slots.register({ name:'sidebar.right.pane.tab', key: ID }, Panel)` —— 面板正文；
  - `Panel` = 状态点 + 工程名 + `iframe`（`http://127.0.0.1:7799/`）+ 暂停/继续/通过/中止/窗口。
- **安装**：`plugin_manager install_bundle` 指向 `lceda-harness/dsh-plugin`，profile 里写成 `link:`，改工作区文件即改插件。
- **控制**：面板按钮 `POST /control`（服务端 CORS 已开），只写队列，由 Agent 在 stage 边界执行。

### 5.2 与 browser-skill 的差异

| | browser-skill | 本方案 |
|---|---|---|
| 通道 | 注入的 `bsk_*` 工具 + 登录态 Chromium | CLI `invoke` + 本地 HTTP 桥 |
| 画面 | 浏览器页面镜像 | EDA 画布 Blob 截图（3–6 s/帧） |
| 介入 | 用户操作浏览器 | 控制队列 + 审批门 + 让出窗口 |
| 依赖 | Chromium 扩展 | 无（只要客户端在跑） |

### 5.3 面板信息架构

```
┌ EDA 观察窗 ─────────────────────────────┐
│ ● XT30 POE Adaptor        layout/place  │
│ ┌─────────────────────────────────────┐ │
│ │        （仪表盘 iframe / 画布）       │ │
│ └─────────────────────────────────────┘ │
│ [暂停][继续][通过][中止]          [窗口]  │
└─────────────────────────────────────────┘
```

侧栏开始页会出现「嘉立创 EDA 观察窗」卡片（与「浏览器」「Browser Skill」并列）。

### 5.4 原生操作模式（CDP 直连，已跑通）

**原理**：LCEDA Pro 是 Electron 41 / Chromium 146 应用，用 `--remote-debugging-port=9222` 启动后暴露完整 CDP。于是可以**直接接管它自己的渲染器**——不需要窗口重父化（SetParent）、不需要屏幕抓取注入，画面和输入都走 Chromium 协议。

实测（本机 4.1.126）：

| 指标 | 数值 |
|---|---|
| `Page.captureScreenshot` | 86–101 ms/帧（约 10 fps 上限） |
| 视口 | 1707×1019 CSS px |
| 帧体积（jpeg q60, scale 0.72） | ≈181 KB |
| `Page.startScreencast` | 2.5 s 内 3 帧（按脏区推，静止时稀疏） |
| `Input.dispatchMouseEvent` | 生效（悬停后画面像素变化已比对） |

**结构**：

```
LCEDA (Chromium) ⇄ CDP ws://127.0.0.1:9222 ⇄ cdp.mjs (HTTP 7800)
                                             ├─ GET /frame   → 最新 jpeg + 视口尺寸
                                             ├─ POST /input  → 鼠标/滚轮/键盘 → Input.dispatch*
                                             └─ GET /native  → native.html（画布 + 输入映射）
```

面板里「操作」标签直接 iframe `http://127.0.0.1:7800/native`：鼠标按下/拖拽/右键菜单、滚轮缩放、键盘快捷键全部转发；`native-start.ps1` 负责「没有 9222 就带参启动 LCEDA，没有 7800 就起桥」。

**能力边界（务必如实告知用户）**：

1. **原生对话框会跑出面板**：打开/保存文件、导出等 OS 级对话框属于 EDA 窗口，不在 iframe 里。
2. **中文 IME 受限**：CDP 的 `Input.insertText` 只能送整段文本，输入法候选框不显示；中文命名建议在 EDA 原生窗口里输入。
3. **必须带参启动**：已经在跑且没有 9222 的实例无法热挂，只能重启（`native-start.ps1` 会处理）。
4. **帧率约 5–8 fps**（面板轮询 + 单帧 180 KB），拖拽有轻微跟手延迟，精修建议用 EDA 原生窗口。
5. **CDP 无鉴权**：9222 打开期间，本机任意进程都能在 EDA 渲染器里执行代码。只绑 `127.0.0.1`，不用时关掉实例。

**为什么不做窗口重父化**：Win32 `SetParent` 把 EDA 的 HWND 塞进 Electron 窗口理论上可行，但会与 DWM/Chromium 合成器打架（子窗口恒在最上层、DPI/焦点/缩放错位），且需要 koffi FFI 与常驻窗口定位同步——收益不如 CDP，风险高一个量级。

---

## 6. 性能与节流

- 抓图**单飞**：同一时刻只允许一个采集进程；缓存 TTL 8 s；面板 9 s 轮询一次。
- 冷启动 9–15 s（含 open/zoom/等待渲染），热抓 3–6 s → 面板显示「更新中」而不是空白。
- 大板（>1000 器件）截图可能 >5 MB：面板侧限制 `max-width`，必要时 `zoomToRegion` 只截关注的区域。
- headless 会话在抓图时会短暂占用 CPU；批量巡检时把间隔拉到 ≥15 s。

---

## 7. 安全边界

1. 面板默认**只读**：按钮只写控制队列，不直接改工程。
2. 危险动作（下单/删工程/`session abort`）必须 `approve`，且日志留痕。
3. 桥只绑 `127.0.0.1`，CORS 允许本机页面；不放公网。
4. 路径白名单：截图只写 `viewer/shots/`；工程只写用户指定目录。
5. 人接管期间 Agent 必须 `paused`，避免并发写。

---

## 8. 落地顺序

| 阶段 | 交付 | 状态 |
|---|---|---|
| P0 | 本地仪表盘（server + HTML + 两个 capture 脚本） | ✅ 已实现并跑通 |
| P0.5 | 服务端自动发现活会话（`session list`）+ `/reset` | ✅ 已实现 |
| P1 | DSH Host 插件（守护服务）+ Client 侧栏面板（开始页卡片 + iframe + 控制按钮） | ✅ 已安装（`link:` 到工作区） |
| P2 | **原生操作模式**：CDP 直连画面 + 输入转发（`cdp.mjs` + `native.html` + `native-start.ps1`） | ✅ 实测 10 fps / 输入生效 |
| P2.5 | 面板内原生 React 渲染（去掉 iframe）、像素→数据坐标批注、CDP 帧率优化（screencast 合流） | 规划 |
