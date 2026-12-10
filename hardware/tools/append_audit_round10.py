#!/usr/bin/env python3
"""Append the round-10 (final pre-layout) audit section to hardware/docs/AUDIT.md."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, "hardware", "docs", "AUDIT.md")

TEXT = """

---

## 第 10 轮：最终 Layout 前电气复核（2026-12-11）

> 触发：主控 MCU 由人工更换为 **ESP32-C3-MINI-1-N4X**（人工删改后必须 Agent Review 再改，本文件即 Review 记录）。
> 方法：`sch_Netlist.getNetlist()` 全工程网表 + `sch_Drc.check()` + `format validate` + 逐器件手册核对（`DATASHEET-PIN-VERIFY.md`）。

### 10.1 复核发现并修复

| 编号 | 问题 | 影响 | 处置 | 验收 |
|---|---|---|---|---|
| F-1 | U3 的 22 个 GND 焊盘（1/2/11/14/36–53）只连成一排导线，**没有挂 GND 网络符号** → 网表里成为自动网 `$2N2293` | 模块地悬空，整机不可能工作 | 在坐标系 (945,540) 放置 GND 网络符号 | GND 132 → **154** 脚，`$2N2293` 消失 |
| F-2 | U3 的 **IO3（焊盘 6）没有导线/网络标签**，NTC 分压输出（NTC_SENSE 只有 R23.1/RT1.2）未进 MCU | 电池温度保护失效 | 补 (820,680)→(745,680) 导线 + `NTC_SENSE` 标签 | NTC_SENSE **3 脚**（R23.1/RT1.2/U3.6） |
| F-3 | **MCP4725 的 A0（U12.6）接 GND → I²C 地址 0x60**，与 Si5351A（无 A0 脚，固定 **0x60**，手册 p18）**地址冲突** | I²C 总线两个器件同地址，DAC 与频综无法共存 | A0 改接 **+3V3**（地址 0x61） | U12.6 进 +3V3；固件须用 0x61 |
| F-4 | **ENC_A 接 IO9（GPIO9 是 strapping BOOT 脚）**，编码器触点抖动拉低会在上电时进入 Joint Download Boot | 概率性"上电不启动" | 与 BOOT_KEY 交换：**BOOT_KEY→IO9、ENC_A→IO8**（IO8 为 "Any value" strapping，Espressif 参考设计亦把 BOOT 放 GPIO9） | BOOT_KEY=U3.23(IO9)、ENC_A=U3.22(IO8) |
| F-5 | **U7 = TLV9061 由 +12V 供电**（手册绝对最大 5.5 V / 推荐 5.5 V） | 调制运放必烧 | 换 **TLV9301IDBVR**（40 V、SOT-23-5、立创 C2867945，GBW 1 MHz 足够 1 kHz 音频） | U7.5=+12V，器件属性为 C2867945 |
| F-6 | **调制器驱动断链**：R11.2 接在 MOD_FB，U7 输出只回到自己的反馈节点；Q7 栅极 / BD139 基极（Q7_GATE）没有任何驱动 | A2A 调幅完全不工作（rfcalc §9-② 独立发现同一问题） | R11.2 改接 **Q7_GATE**；MOD_FB = R9.1/R10.1/C42.1/U7.IN−；P6 用 `tools/route_page.py` 全页重路由 | MOD_DRV(2)、MOD_FB(4)、Q7_GATE(4，含 R11.2) |

> F-6 修复中曾把 P6 的线组按"展平折线"误重建，造成 MOD_FB/GND 等网络短接（DRC `ONENETNAME`）。已用**快照 + 正确的逐页坐标系**（`_pins_p6.json`，只开 P6 页取几何）配合 `route_page.py` 重路由，并与修复前网表逐脚 diff，确认**只存在 4 处预期差异**（R11.2 及 U7 换件后的脚号重排）。

### 10.2 数据手册核对（详见 `DATASHEET-PIN-VERIFY.md`）

- 手册库 13 → **22 份**（新增 MCP4725、BQ77915、IP2368、S8050、BAT54S、B5819W、B340A、SMBJ15A、TLV9301），全部带 SHA-256 与来源 URL。
- 逐脚核对 11 类 IC/晶体管**全部一致**；共列出 **19 条异常（P-01…P-19）**，本轮已修 4 条（P-02/P-10/P-14/P-19）。
- **仍待处理（进入 Layout 前必须清零）**：
  - 🔴 **P-01 BQ77915 的 AVDD(pin2)/VTB(pin19) 直连 BAT_B+(12.6 V)，手册绝对最大 3.6 V** → 需串限流电阻 + 3.3 V 稳压/齐纳；
  - 🔴 **P-18 PACK_NEG（Q10.S）未接 GND** → 电池负端到系统地无通路；
  - 🟠 P-03 SRP/SRN 反接；P-04 PRES 接 GND（进入 HIBERNATE）；P-05 IP2368 VBUSG 短到 VBUS；P-09 IP2368 半桥 7 个驱动脚悬空且 BOM 无 4×NMOS；P-11 IP2368 LX(28) 误接电感节点；P-13 D3 B5819W 阴阳极反接
  - 🟡 P-06/P-07/P-08/P-12/P-16 等配置/去耦项
  - ℹ️ P-15 已被 F-6 修复（报告 round5 之后的新网表复核）

### 10.3 验收（本轮结束状态）

| 项 | 结果 |
|---|---|
| 网络 | **109 个**（原 110，`$2N2293` 并入 GND） |
| 单脚网 | **0** |
| DRC | **0 条**（原 ATTRMATCHCODE 1 + CHECKFLOATPIN 1 在 MCU 重新标准化/落盘后消失） |
| 7 页 `format validate` | **全部 0 error** |
| 与修复前网表 diff | 仅 4 条预期差异（R11.2 → Q7_GATE；U7 三脚因换件重排） |
| 关键网抽查 | +3V3 28、+12V 15、GND 153、BAT_B+ 13、BAT_B− 7、I2C 7/7、USB 4/4、MOD_DRV 2、MOD_FB 4、Q7_GATE 4、TX/REV_FWD 3/3 |

### 10.4 新增/更新文档

| 文件 | 内容 |
|---|---|
| `hardware/docs/DATASHEET-PIN-VERIFY.md` | 22 份手册清单 + 21 张逐脚核对表 + P-01…P-19 异常 |
| `hardware/docs/RF-CALC.md` | 3.5 M/144 M 滤波、PA、加感线圈、天线长度全量计算（可复算脚本） |
| `hardware/docs/GPIO-MAP.md` | ESP32-C3 53 焊盘逐个功能/网络/strapping 分析 |
| `hardware/docs/ANTENNA-SELECTION.md` | 拉杆天线淘宝选型、安装建议、调谐程序 |
| `hardware/bom/BOM-COSTED.csv` / `hardware/bom/BUDGET.md` | 逐料号核价与单板/小批量预算 |
| `hardware/docs/SCHEMATIC-DESIGN-SPEC.md` | 原理图设计说明书（总） |
"""

with io.open(P, "a", encoding="utf-8") as f:
    f.write(TEXT)
print("appended", len(TEXT), "chars ->", P)
