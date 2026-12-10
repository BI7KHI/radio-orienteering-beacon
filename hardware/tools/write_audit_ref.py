#!/usr/bin/env python3
"""Append the reference-comparison section to AUDIT.md (idempotent)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, "hardware", "docs", "AUDIT.md")

SECTION = """
## 参考工程比对

对照 `C:/Users/Admin/Documents/LCEDA-Pro/projects/120W小米+140Wpd快充` 分析出的人工布线约定：

| 项 | 参考工程 | 本工程当前 |
|---|---|---|
| 导线存储 | 64 组 WIRE / 166 段 LINE，平均 2.6 段一组 | 每组一根 20 单位短桩 |
| 网络名属性 | `NET` 属性，29 个 `valueVisible=false`、21 个 true | 全部 true（标签可见） |
| 网络标签 | `_NETLABEL_` 属性单独放置 | 无（用导线自带名） |
| 电源符号 | 独立 placeholder 器件 + 短导线 | 已移除（曾误加 475 个） |
| 连通方式 | 端点重合 + 同名 | 同名 |

本轮尝试过两条"实线布线"路线并回滚：

1. **A\\* 迷宫布线**（`hardware/tools/route_page.py`）：能生成真实走线，但导线会压过
   其它网络引脚把脚抢进本网——实测把 `+12V` 撑到 229 脚、并掉 GND；加引脚占用屏蔽后
   部分引脚又不可达。
2. **电源符号替代短桩**：`addNetFlag(type='Power', net=...)` 的 net 参数不生效，
   475 个符号全部并入 `+12V`，已全部删除。

结论：当前回到"每脚短桩 + 网络名"的标签式布线，电气正确、DRC 干净；
参考工程的实线风格需先解决上述两个问题再做一轮。

### 本轮验收

| 项 | 值 |
|---|---|
| `format validate` | 六页 **0 error**（P6 的 3 条 `SCHEMA_REQUIRED` 已修） |
| ERC | **0 error / 10 warning** |
| 网络 | 70 个，69 个 ≥2 脚，**0 单脚网** |
| GND / +3V3 / +12V | 107 / 21 / 15 脚 |
"""

t = open(P, encoding="utf-8").read()
if "## 参考工程比对" not in t:
    open(P, "w", encoding="utf-8").write(t.rstrip() + "\n" + SECTION)
    print("AUDIT updated")
else:
    print("already present")
