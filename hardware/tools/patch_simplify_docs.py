import io

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"

# 1) AUDIT round-13
p = ROOT + r"\hardware\docs\AUDIT.md"
t = io.open(p, encoding="utf-8").read()
add = """

---

## 第 13 轮：射频系统简化（删除 144 MHz 发射机，2026-12-12）

### 13.1 删除内容

| 范围 | 内容 | 结果 |
|---|---|---|
| P6 整页 | `P6_PA_144`（43 器件）：预滤 L13–L16/C30–C32、2SC3357 驱动/末级、BD139 调幅、TLV9301 环路、7 阶 LPF、J6 | **页面删除**（7 页 → 6 页） |
| P4 | 144 MHz 输出 J3；Si5351 CLK1（pin 9） | J3 删除，CLK1 置 **NC**，CLK2 保持 NC |
| P7 | 144 MHz 天线口 J8、ESD 管 D8、反向取样 R65 | 删除；保留 J7/D7 与 FWD/REV 检波（单波段） |
| P3 | MCP4725（U12）A2A 音源、TONE_1K 链路 | 删除；U3.TXD0 置 NC；I²C 仅剩 Si5351/OLED 等 |
| 文档 | RF-System.md 重写为单波段 V2.0；README/SPEC/BUDGET 同步 | 见下 |

### 13.2 删除后复验

| 检查 | 结果 |
|---|---|
| 网表 | **98 网络 / 0 单脚网**（原 123 → 98，减少 25 个 144 相关网络） |
| 关键网 | TX_FWD 2（R64.2/D4.1）、TX_REV 2（D5.1/R66.2）、ADC_VSWR_FWD/REV 各 3、GND 141 |
| 7→6 页 `format validate` | **全部 0 error** |
| DRC | **1 条 `ATTRMATCHCODE` 警告**（与 144 无关，9 个新/二供器件库编号差异） |
| BOM | **79 行 / 161 位号**（原 97 行 / 209 位号，删除 48 位号） |
| 电子料 | **¥100.74/板**（原 ¥134.01，省 ¥33.27）；单板 ¥724.46；10 片 ¥684.05/板 |

### 13.3 页面备注同步

- P4：`CLK0 = 3.510-3.600 MHz (A1A, 1-5 W); CLK1 disabled, pin 9 NC`；
- P7：删除 "144 MHz SMA" 文字，注释改为单波段 VSWR；
- P3：删除 MCP4725 注释，合并到 MCU/I²C 注释；
- 渲染检查：`P4_Synth-render-simplified.png`、`P7_Antenna-render-simplified.png`、`P3_MCU-render-v2.png`。
"""
if "第 13 轮" not in t:
    io.open(p, "w", encoding="utf-8").write(t.rstrip() + add)
    print("AUDIT round-13 appended")

# 2) RF-CALC.md header note
p2 = ROOT + r"\hardware\docs\RF-CALC.md"
t2 = io.open(p2, encoding="utf-8").read()
note2 = """> **注意（V2.0，2026-12-12）**：本题主已简化为**单波段 3.5 MHz**。本文件中 **144 MHz 相关章节（§3、§9 中的 144 项、天线偶极等）为历史计算记录**，仅供参考，对应电路 `P6_PA_144` 已随 V2.0 删除；现行有效部分为 3.5 MHz 链路（§1/§2/§4–§8 中 3.5 MHz 相关）。

"""
if "V2.0，2026-12-12" not in t2:
    # insert after first heading line block (after the first blank line following title)
    lines = t2.splitlines(True)
    out = []
    inserted = False
    for i, ln in enumerate(lines):
        out.append(ln)
        if not inserted and i >= 1 and ln.strip() == "" and lines[i - 1].startswith("#"):
            out.append(note2)
            inserted = True
    io.open(p2, "w", encoding="utf-8").write("".join(out))
    print("RF-CALC note inserted:", inserted)

# 3) ANSYS-SIM.md header note
p3 = ROOT + r"\hardware\docs\ANSYS-SIM.md"
t3 = io.open(p3, encoding="utf-8").read()
note3 = """> **注意（V2.0，2026-12-12）**：144 MHz 发射机已删除，`dip144.aedt` 为历史模型，不再用于本设计；现行仿真对象仅 `whip35.aedt`（3.5 MHz 加感鞭）。

"""
if "V2.0，2026-12-12" not in t3:
    lines = t3.splitlines(True)
    out = []
    inserted = False
    for i, ln in enumerate(lines):
        out.append(ln)
        if not inserted and i >= 1 and ln.strip() == "" and lines[i - 1].startswith("#"):
            out.append(note3)
            inserted = True
    io.open(p3, "w", encoding="utf-8").write("".join(out))
    print("ANSYS note inserted:", inserted)

# 4) DATASHEET notes
p4 = ROOT + r"\hardware\docs\DATASHEET-PIN-VERIFY.md"
t4 = io.open(p4, encoding="utf-8").read()
note4 = """> **注意（V2.0，2026-12-12）**：144 MHz 链路已删除，本文件中 **2SC3357 / BD139 / TLV9301 / MCP4725** 等器件的核对仅作历史参考；现行器件以 `DATASHEET-VERIFY-V2.md` 为准。

"""
if "V2.0，2026-12-12" not in t4:
    lines = t4.splitlines(True)
    out = []
    inserted = False
    for i, ln in enumerate(lines):
        out.append(ln)
        if not inserted and i >= 1 and ln.strip() == "" and lines[i - 1].startswith("#"):
            out.append(note4)
            inserted = True
    io.open(p4, "w", encoding="utf-8").write("".join(out))
    print("DATASHEET note inserted:", inserted)

# 5) DATASHEET-VERIFY-V2 note
p5 = ROOT + r"\hardware\docs\DATASHEET-VERIFY-V2.md"
t5 = io.open(p5, encoding="utf-8").read()
old5 = "> 此后 P1 已重画（IP2368 → BQ25792+CH224Q）并按 BQ77915 手册修正支持电路，本页给出**修正后的复核**。"
new5 = old5 + "\n>\n> **2026-12-12 追加**：144 MHz 发射机已删除；U12 MCP4725 已删除。本页中 144/A2A 相关结论仅作历史记录。"
if old5 in t5 and "2026-12-12 追加" not in t5:
    io.open(p5, "w", encoding="utf-8").write(t5.replace(old5, new5))
    print("V2 verify note updated")
