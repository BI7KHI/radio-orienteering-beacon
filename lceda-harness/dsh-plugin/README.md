# dsh-lceda-view —— 嘉立创 EDA 观察窗（DSH 侧栏插件）

把 `lceda-harness/viewer` 的本地仪表盘接进 DSH 右侧栏：看画布、看进度、暂停/通过/中止。

## 结构

```
dsh-plugin/
├── package.json        dsh.bundle.patch + dsh.client(platform: web)
├── cordis.patch.yml    insert id=lceda-view name=@local/dsh-lceda-view
├── index.js            Host：启动/守护 viewer/server.mjs
├── client.js           浏览器：注册 sidebar tab 类型 + 引导页卡片 + iframe 面板
├── locale/{en,zh}.json 插件标题/描述
└── docs/DETAIL.md      插件详情页
```

## 已安装状态（本机）

```json
// ~/.dsh/profiles/desktop/package.json
"@local/dsh-lceda-view": "link:C:/Users/Admin/Desktop/radio-orienteering-beacon/lceda-harness/dsh-plugin"
```

`link:` 意味着**改工作区文件即改插件**；profile 的 `patchReload: live` 会重载补丁层，客户端模块改动刷新页面后生效。

安装（换机器时）：

```powershell
# 在 DSH 里调用 plugin_manager：
#   action=install_bundle  target=<绝对路径>\lceda-harness\dsh-plugin
```

卸载：

```
plugin_manager action=remove_bundle target=@local/dsh-lceda-view
```

## 两种模式

面板只显示 **实时画面**（`http://127.0.0.1:7800/native`）：就是 EDA 本体，点/拖/右键/滚轮都能编辑（CDP 直连，5–8 fps）。没有对话、没有模式切换——对话在当前 session 里。阶段/日志/暂停/通过这类仪表盘能力仍在 `http://127.0.0.1:7799`，需要时单独打开。

一把启动（LCEDA 没开也行）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File lceda-harness\viewer\flow.ps1 -Project "C:/path/proj.eprj2"
```

它负责：带 `--remote-debugging-port=9222` 启动 LCEDA、起 7799/7800、**可见方式**打开工程、把桥切到该窗口，并在 10 秒内自动关掉挡画面的「新版本」提示框。

它会按需启动 LCEDA（带参）和 `cdp.mjs`（7800）。

**限制**：原生对话框（打开/保存）会出现在 EDA 窗口而非面板；中文 IME 受限；9222 无鉴权，只绑本机。

## 运行时行为

- Host 插件激活时探测 `http://127.0.0.1:7799/state`；不健康才拉起 `server.mjs`（用 `ELECTRON_RUN_AS_NODE` 借 DSH 的 Electron 当 node，找不到 node 也能跑）。
- Client 插件注册：
  - tab 类型 `kind: "lceda"`，标题「嘉立创 EDA」；
  - 引导页卡片「嘉立创 EDA 观察窗」（侧栏 → 开始页可见）；
  - 面板：状态点 + 工程名 + iframe 仪表盘 + 暂停/继续/通过/中止/窗口。
- 面板按钮直接 `POST http://127.0.0.1:7799/control`（服务端已开 CORS），**不直接改 EDA**。

## 验证清单

1. `Get-NetTCPConnection -LocalPort 7799` 有监听 → Host 已拉起服务。
2. `Invoke-RestMethod http://127.0.0.1:7799/state` 返回 JSON。
3. DSH 侧栏开始页出现「嘉立创 EDA 观察窗」卡片，点开是画布面板。
4. 有活着的 EDA 会话时面板出图（冷启动 9–15 s）。

## 排错

| 现象 | 原因 | 处理 |
|---|---|---|
| 卡片不出现 | 客户端模块未加载 | 刷新页面；查 `~/.dsh/logs/desktop-next.log` 的 `[renderer] console` |
| 面板「观察窗未启动」 | 7799 无服务 | `node lceda-harness/viewer/server.mjs --port 7799` |
| 一直空白图 | 无活会话 / 渲染未完成 | 开会话；减少频次，等 zoom 后 2.5 s |
| 按钮无反应 | CORS 被拦 | 浏览器控制台看错误；服务端已发 `ACAO:*` |
