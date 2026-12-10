# LCEDA 协作观察窗（P0）

一个本地仪表盘：实时看 EDA 画布、看 Agent 的阶段进度、用按钮/批注介入。

## 启动

```powershell
$exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
# 1) 开一个会话（headless 也能截图）
$open = & $exe open --path 'C:/path/proj.eprj2' --headless true | Out-String
$sid = ($open | ConvertFrom-Json).value.sessionId

# 2) 起观察窗
node .\server.mjs --session $sid --port 7799
# 浏览器打开 http://127.0.0.1:7799
```

Agent 侧推进度（PowerShell 注意用 UTF-8 字节，否则中文乱码）：

```powershell
$json = '{"project":"XT30","stage":"layout/place","status":"running","log":["placing R1"]}'
Invoke-RestMethod -Uri 'http://127.0.0.1:7799/state' -Method Post -ContentType 'application/json; charset=utf-8' `
  -Body ([Text.Encoding]::UTF8.GetBytes($json))
```

取人工控制：

```powershell
Invoke-RestMethod -Uri 'http://127.0.0.1:7799/control?since=0' | ConvertTo-Json -Depth 5
```

## 界面能做什么

- **原理图 / PCB** 切换：`capture.js` / `capture_pcb.js` 分别抓最近画布。
- **刷新截图**：强制抓一帧（冷启动 9–15 s，热抓 3–6 s）。
- **暂停 / 继续 / 单步 / 通过 / 驳回 / 中止**：只写控制队列，由 Agent 在 stage 边界执行。
- **点击截图写批注**：记录像素坐标 + 文字，Agent 在下一阶段读取。
- **阶段条 / 日志**：Agent 通过 `/state` 推送。

## 采集脚本的硬要求（踩过的坑）

1. 必须 `zoomToAllPrimitives()`（或 `zoomToBoardOutline()`），否则截到**全白**。
2. 缩放后 **等 ≥2.5 s** 再截，渲染是异步的。
3. `saveFileToFileSystem` 必须带 `--ext-uuid eda`，否则抛外部交互权限错误。
4. 路径用正斜杠或双反斜杠；`--args` 传 JSON 在 PowerShell 下容易被吃掉，**把输出路径写死在脚本里**最稳。

## 文件

| 文件 | 作用 |
|---|---|
| `server.mjs` | 本地 HTTP 桥（state / shot / control / note / capture） |
| `index.html` | 仪表盘页面（无构建、无依赖） |
| `capture.js` | 抓原理图 |
| `capture_pcb.js` | 抓 PCB |
| `shots/live.png` | 最新一帧 |
| `state.json` / `control.jsonl` | 状态与控制队列（可审计） |

## 限制

- 截图是**最近一次渲染区域**，不是整板缩略图；要看别处先用 `zoomToRegion` / `navigateToCoordinates`。
- 批注坐标目前是**图片像素**，不是 EDA 数据坐标（`VISUALIZATION.md` §3.3 有 P1 方案）。
- 一台机器建议只开一个观察窗实例（端口固定 7799）。
