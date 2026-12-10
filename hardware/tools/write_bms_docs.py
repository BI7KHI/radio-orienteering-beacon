#!/usr/bin/env python3
"""Append P7/BMS notes to README and AUDIT."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
README = os.path.join(ROOT, "hardware", "README.md")
AUDIT = os.path.join(ROOT, "hardware", "docs", "AUDIT.md")

readme_add = """
## 电源方案升级：3S 18650 + BMS + PD 充电（P7_BMS）

电源从"单节锂电 + DC 座"升级为**三节 18650 串联（3S，9.0–12.6 V）**，新增图页
`P7_BMS`，选型见 `docs/BMS-SELECTION.md`。

| 环节 | 器件 | LCSC | 说明 |
|---|---|---|---|
| 保护 + 均衡 | BQ7791500PWR | C2876946 | 3S 过充/过放/过流/短路/过温 |
| PD 受电 | CH224K | C970725 | 请求 20 V |
| 充电 | CN3767 | C81968 | 3S CC/CV 1.5 A → 12.6 V |
| 电源开关 | AO3407 + SS-12D00 | C727158 / C22355741 | 高边 P-MOS + 机械开关 + 软启动 RC |
| 电池接口 | XH2.54-4P | C2932680 | B− / B1 / B2 / B+ |
| 输出 | HDR 1x2P | C124375 | → `+12V`（与 P1 同名合并） |

图页内含 27 个器件、19 条网络，已布线并通过校验。

**待确认**：
1. BQ77915 阈值是出厂定制项，采购前需核对 C2876946 的具体阈值版本。
2. 当前 R40–R42 为"常接泄放式"均衡电阻（直接跨电芯）；量产应改为由 BQ77915 的
   CBO/CBI 控制外部均衡管，或选用带内置均衡开关的变体，避免持续泄放。
3. CN3767 输入耐压需按数据手册复核（PD 20 V 输入下 ≥26 V 余量）。
"""

audit_add = """
## P7_BMS 图页（3S 电源）

| 项 | 值 |
|---|---|
| 器件 | 27 个（BMS / PD / 充电 / 开关 / 连接器 / 无源件） |
| 网络 | 19 条，全部 ≥2 脚 |
| `format validate` | 0 error |
| ERC | 0 error（FLAGTONET 2、ATTRMATCHCODE 2、CHECKFLOATPIN 1 为告警） |

关键网络：`BAT_B+`(11 脚) / `BAT_B-`(7) / `CELL1_P`(5) / `CELL2_P`(5) / `SENSE`(4) /
`GATE_CTRL`(4) / `NTC_TS`(3) / `DSG_G` / `CHG_G` / `FET_MID` / `PACK_NEG` / `USB_VBUS` /
`USB_CC1` / `USB_CC2` / `USB_DP` / `USB_DM` / `CHG_OUT` / `12V`（跨页合并 P1）。

**遗留**：
- R40–R42 目前是常接泄放，需改为 BQ77915 CB 控制的外部均衡管；
- BQ77915 阈值版本、CN3767 输入耐压需按数据手册复核；
- 电池 NTC 已接 `NTC_TS`，但 TS 分压电阻（R46=100k）取值需按 10k B3950 复核。
"""

for path, marker, text in ((README, "电源方案升级：3S 18650", readme_add),
                           (AUDIT, "## P7_BMS 图页", audit_add)):
    t = open(path, encoding="utf-8").read()
    if marker in t:
        print("skip", os.path.basename(path))
        continue
    open(path, "a", encoding="utf-8").write(text)
    print("updated", os.path.basename(path))
