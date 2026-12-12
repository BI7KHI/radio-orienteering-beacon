import io
import re

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"

def patch(path, pairs, name, regex=False):
    t = io.open(path, encoding="utf-8").read()
    miss = 0
    for a, b in pairs:
        if regex:
            t, n = re.subn(a, b, t)
            if n == 0:
                miss += 1
                print("MISS[%s]:", a[:60])
        else:
            if a not in t:
                miss += 1
                print("MISS[%s]:" % name, a[:70])
            t = t.replace(a, b)
    io.open(path, "w", encoding="utf-8").write(t)
    print("%s patched, misses=%d" % (name, miss))

# README
patch(ROOT + r"\README.md", [
    ("P4 → P5 → P7", "P4 → P5 → P6"),
    ("`P7_Antenna-render-simplified.png`", "`P6_Antenna-render-layoutR1.png`"),
], "README")

# RF-System
patch(ROOT + r"\hardware\docs\RF-System.md", [
    ("P4_Synth / P5_PA_3V5 / P7_Antenna", "P4_Synth / P5_PA_3V5 / P6_Antenna"),
    ("删除** P7 的 144 MHz 天线口", "删除** P6 的天线口"),
    ("与 P7 的 J7 BNC 同名合并", "与 P6 的 J7 BNC 同名合并"),
    ("## 4. 单波段 VSWR 检测（P7_Antenna）", "## 4. 单波段 VSWR 检测（P6_Antenna）"),
    ("P4 的 CLK1、P7 的 J8/D8/R65", "P4 的 CLK1、P6 的 J8/D8/R65"),
], "RF-System")

# SPEC page table + references
patch(ROOT + r"\hardware\docs\SCHEMATIC-DESIGN-SPEC.md", [
    ("| P7 | `P7_Antenna.esch2` |", "| P6 | `P6_Antenna.esch2` |"),
    ("P4 的 J3/CLK1、P7 的 J8/D8/R65", "P4 的 J3/CLK1、P6 的 J8/D8/R65"),
    ("（P7 备注已注明", "（P6 备注已注明"),
], "SPEC")

# LAYOUT-CHECK-R1
patch(ROOT + r"\hardware\docs\LAYOUT-CHECK-R1.md", [
    ("P5_PA_3V5 / P7_Antenna", "P5_PA_3V5 / P6_Antenna"),
    ("P4/P7 未在本轮手工改动", "P4/P6 未在本轮手工改动"),
], "LAYOUT-R1")

# ANSYS-SIM (current-facing reference)
patch(ROOT + r"\hardware\docs\ANSYS-SIM.md", [
    ("对应原理图：P7_Antenna", "对应原理图：P6_Antenna"),
    ("来自 RF-System.md / P7_Antenna", "来自 RF-System.md / P6_Antenna"),
], "ANSYS-SIM")

# AUDIT round-19
p = ROOT + r"\hardware\docs\AUDIT.md"
t = io.open(p, encoding="utf-8").read()
add = """

---

## 第 19 轮：图页重命名（P7_Antenna → P6_Antenna）后的电气复核（2026-12-12）

用户将天线页 `P7_Antenna.esch2` 重命名为 `P6_Antenna.esch2`（页号 6/6），图幅差异按要求忽略。

**复核方法**：逐脚网表 diff（对比 R1 检查基线）+ DRC + `format validate` + 器件重叠 + 全页间距扫描。

| 项 | 结果 |
|---|---|
| 页结构 | 6 页：P1_BMS / P2_Power / P3_MCU / P4_Synth / P5_PA_3V5 / **P6_Antenna**，页号 1–6，版本均 V2.1 |
| 网表 | **102 网络 / 0 单脚网**；逐脚 diff 仅 `R66.1/R66.2` 两脚对调（1 kΩ 无极性，等价） |
| DRC | 仅 1 条 `ATTRMATCHCODE`（预期） |
| `format validate` | 6 页全部 0 error / 0 warning |
| 器件重叠 | 0 |
| 间距扫描（6 页 532 脚） | 不同网络引脚 <10 单位 **0 对**；不同网络线端 <5 单位 **0 对**；重合引脚均为同网络正常合并（P1：R81/R43、C7/C8、C8/C48；P4：Y2/C9、Y2/C10；P5：R14/R15） |
| 页面文字 | P6 标题栏文字 "P7 ANTENNA..." 已改为 **"P6 ANTENNA PORTS + VSWR DETECTOR"** |

**结论**：重命名未影响任何电气连接（跨页网络按网名合并，与页名无关）；电气连接正确。
"""
if "第 19 轮" not in t:
    io.open(p, "w", encoding="utf-8").write(t.rstrip() + add)
    print("AUDIT round-19 appended")
