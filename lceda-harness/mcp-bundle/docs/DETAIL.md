# lceda-mcp（可选兼容层）

把本机嘉立创EDA专业版的**内置 MCP 服务器**接到 DSH。纯配置 bundle，无 Host/Client 代码。

## 安装

1. 复制本目录到任意本地路径（或直接在 DSH 里用 `plugin_manager` 的 `install_bundle` 指向该目录）。
2. 安装/启用后，工具以 `mcp__lceda__<tool>` 出现。

## 实测到的工具面（4.1.126）

只有 3 个元工具：

| 工具 | 入参 |
|---|---|
| `lceda-pro.help` | `{path?}` |
| `lceda-pro.discover` | `{query, limit?}` |
| `lceda-pro.call` | `{path, input: object}` |

`call` 的 `path` 就是 CLI 命令路径：`open` / `session.list` / `invoke` / `doc.api` / `format.validate` …
`invoke` 示例：

```json
{"path":"invoke","input":{"session":"<sessionId>","code":"return await eda.dmt_Project.getCurrentProjectInfo()"}}
```

## 已知代价（用前先看）

- **无类型 schema**：`input` 是自由对象，模型必须先 `help`/`discover`，参数错了才知道。
- **二次编码**：结果是 `content[].text` 里的 JSON 字符串。
- **中文乱码**：实测 `session.list` 的窗口标题经 HTTP 传输变成 `åç«...`；工程名/位图页名含中文时会受影响。走 CLI 直连无此问题。
- **会话要自己管**：`open` 的 sessionId 不在协议里，忘了 `close` 会堆窗口。
- 每个业务动作多一跳（MCP → HTTP → CLI → bridge）。

## 什么时候值

- 需要 Claude Code / Cursor 等**其它客户端**同时驱动同一台机器的 EDA；
- 需要远程/跨机（改 `transport: streamable-http` + `url` + `--token`）；
- 需要进程隔离做实验。

单机只给 DSH 用时，直接 `lceda-pro invoke` + `lceda-eda` skill 更短、更可控。
