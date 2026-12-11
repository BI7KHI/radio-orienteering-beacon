import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\SELECTION-V2.md"
t = io.open(p, encoding="utf-8").read()
old = "## 8. 下一步（按 `SCHEMATIC-STYLE.md` 执行）"
new = """## 8. 执行记录（本轮已落图）

| 序号 | 动作 | 结果 |
|---|---|---|
| 1 | Q13（蜂鸣器驱动）S8050→**S9013** | ✅ 已替换并复验：Q13.1=BUZZER_B(B)、Q13.2=GND(E)、Q13.3=BZ_N(C) |
| 2 | L2 22 µH → **YNR6045-220M** | ✅ 已换（`replace()` 因符号外框限制被拒，改"删+原位重放"）：L2.1=PH_35、L2.2=+PA35V |
| 3 | L6 1 µH → **ANR6045T1R0N** | ✅ 同上：L6.1=PA_DRAIN、L6.2=LPF1 |
| 4 | 换料后复验 | ✅ **109 网络 / 0 单脚网 / DRC 0 / 7 页 validate 0**；BOM 已重新导出（V1.2-draft） |
| 5 | U5 TPS54331DR、Q8 IRF510PBF、RT1/RT2 NTC、F1 PTC | ⏳ `replace()` 因**符号外框尺寸偏差 >5%** 被拒（`REPLACE_REJECTED`），需"删+原位重放+重连引脚"，下一轮处理 |
| 6 | P1 充电链路（BQ25792 + CH224Q） | ⏳ 待重画（本轮已完成选型与手册核对） |

## 9. 下一步（按 `SCHEMATIC-STYLE.md` 执行）"""
assert old in t, "anchor not found"
t = t.replace(old, new)
io.open(p, "w", encoding="utf-8").write(t)
print("SELECTION-V2 §8 updated")
