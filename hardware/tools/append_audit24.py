import io

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
text = """

---

## 第 24 轮：P2 Q1/D2、P6 检波衰减与天线 TVS（2026-12-12）

按用户选择继续关闭 F-06/F-07/F-08。

**P2 输入保护（F-06）**
- Q1 AO3401A（Vgs±12 V）→ **AO3407A（Vgs±20 V，C727158）**；**删除 D2 BZT52C10S**（原先 10 V 稳压管直接并在 `FUSED_12V` 母线，Vbat>10 V 会钳位/跳 PTC）。
- 验证：`FUSED_12V` = D1.1/F1.2/Q1.S；`+12V` = Q1.D + 后级；无单脚网。

**P6 检波器（F-07）**
- 原 R64/R66=1 kΩ，峰值检波直接进 TLV9061（输入绝对最大 3.8 V），4 W 时约 19.7 V。
- 改 R64/R66=**10 kΩ**，TX_FWD/TX_REV 对地各加 **R87/R88 1 kΩ**（分压≈1/11）：4 W 时约 1.8 V（检波后约 1.5 V）；R64/R66 功耗约 16 mW。
- 链路：TX_FWD=R64.2/R87.1/D4.1；TX_REV=D5.1/R66.1/R88.1；FWD_DET/REV_DET 到 U8/U9 不变。

**P6 天线 TVS（F-08）**
- D7 SMBJ15A（待机 15 V）→ **SMBJ30A（C113998，待机 30 V）**；删除原 D7 的旧连线后以 ANT_3V5/GND 标签重建，`ANT_3V5` 恢复 5 脚（L4.2/R64.1/J7.5/R66.2/D7.1）。

**验证**
| 项 | 结果 |
|---|---|
| 网表 | **107 网络 / 0 单脚网** |
| DRC | 仅 6 条 warning `ATTRMATCHCODE`（R64/C79/C80/R84/R66/D7，待器件标准化），无 error/悬空/单端 |
| 器件重叠 | 0 |
| BOM | **78 行 / 177 位号**；缺 LCSC/封装/厂商料号 = 0 |

**仍待办**：F-09 VSWR 方向性（V1 变压器式定向耦合器）。
"""
with io.open(path, "a", encoding="utf-8") as f:
    f.write(text)
print("ok")
