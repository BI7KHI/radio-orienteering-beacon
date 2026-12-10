# 嘉立创 EDA 观察窗

把 `lceda-harness/viewer` 的本地仪表盘接进 DSH 右侧栏。

## 它做什么

- **看**：实时抓取 LCEDA 画布（原理图 / PCB），显示工程名、阶段、状态与日志。
- **控**：暂停 / 继续 / 单步 / 通过 / 驳回 / 中止。按钮只写控制队列，由 Agent 在 stage 边界读取执行——不会和人同时改工程。
- **批注**：在完整仪表盘里点截图任意位置写批注，Agent 下一阶段读取。
- **接管**：`窗口` 按钮打开完整仪表盘；需要亲手改时让 Agent `activate` 窗口即可。

## 依赖

1. 本机装有嘉立创EDA专业版（`lceda-pro.exe`）。
2. `lceda-harness/viewer/server.mjs` 可被找到：插件会依次尝试
   - 配置项 `viewerServer`（绝对路径）
   - `<插件目录>/viewer/server.mjs`
   - `<插件目录>/../viewer/server.mjs`
   - `C:/Users/Admin/Desktop/radio-orienteering-beacon/lceda-harness/viewer/server.mjs`
3. Node.js 在 PATH 中；否则插件用 `ELECTRON_RUN_AS_NODE` 兜底。

## 使用

1. 开一个 EDA 会话（headless 即可）：
   `lceda-pro open --path <工程> --headless true`
2. 侧边栏 → 引导页「嘉立创 EDA 观察窗」；或直接访问 `http://127.0.0.1:7799/`。
3. 面板顶部圆点：绿=运行、黄=暂停/等待审批、红=异常。
4. 抓图是**按需**的：打开时抓一帧，之后每 9s 刷新；冷启动 9–15s 内可能显示「更新中」。

## 面板内容

只显示 **实时画面** `http://127.0.0.1:7800/native`：鼠标/右键/滚轮/键盘转发到 EDA 渲染器（CDP），可以直接在面板里编辑原理图/PCB。人机对话在当前 session 里，面板不含聊天。

阶段、日志、暂停/继续/通过/中止这些仪表盘能力仍在 `http://127.0.0.1:7799/`，需要时单独打开。

启动：`viewer/flow.ps1 -Project <工程>`，会自动带 `--remote-debugging-port=9222` 启动 LCEDA、起两个服务、可见方式打开工程并把画面桥切到该窗口。

## 限制

- 画布截图来自 `getCurrentRenderedAreaImage`（观察模式），只截**当前渲染区域**。
- 操作模式 5–8 fps，拖拽略有延迟；**原生对话框**（打开/保存/导出）会出现在 EDA 窗口，不在面板内。
- **headless 会话不能投屏**（CDP 对隐藏窗口截图会挂起），要同步画面必须可见窗口。
- 中文输入法在操作模式下不可用（`Input.insertText` 只能送整段文本）。
- CDP 端口无鉴权：只在需要时开启，且只绑 `127.0.0.1`。

## 投屏注意

- 画面优先走 `Page.startScreencast`，只在页面真的绘制时推帧；4 秒一次兜底截图。这样不会强迫真实窗口重绘，避免窗口角落闪白。
- 若仍看到窗口闪烁，`GET http://127.0.0.1:7800/calm?on=1` 可暂停推帧辅助定位。
- 右键依赖 `buttons` 位掩码（右=2），已修；左/中/右、滚轮、拖拽都走 `Input.dispatchMouseEvent`。
