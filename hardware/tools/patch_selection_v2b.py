import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\SELECTION-V2.md"
t = io.open(p, encoding="utf-8").read()
old = "| 4 | 换料后复验 | ✅ **109 网络 / 0 单脚网 / DRC 0 / 7 页 validate 0**；BOM 已重新导出（V1.2-draft） |"
new = """| 4 | F1 PTC → **1210L110/16WR（C720185）** | ✅ 已换（删+原位重放+重连）：F1.1=+12V_IN、F1.2=FUSED_12V |
| 5 | RT1/RT2 NTC → **KNTC0603/10KJ3950（C20612968）** | ✅ 已换：RT1.1=GND/RT1.2=NTC_SENSE；RT2.1=GND/RT2.2=NTC_TS |
| 6 | 换料后复验 | ✅ **109 网络 / 0 单脚网 / DRC 0 / 7 页 validate 0**；BOM 已重新导出（V1.2-draft） |"""
assert old in t
t = t.replace(old, new)
old2 = "| 5 | U5 TPS54331DR、Q8 IRF510PBF、RT1/RT2 NTC、F1 PTC | ⏳ `replace()` 因**符号外框尺寸偏差 >5%** 被拒（`REPLACE_REJECTED`），需\"删+原位重放+重连引脚\"，下一轮处理 |"
new2 = "| 7 | U5 TPS54331DR、Q8 IRF510PBF | ⏳ `replace()` 因**符号外框尺寸偏差 >5%** 被拒（`REPLACE_REJECTED`；U5 旧符号高 50 vs 新 80，Q8 宽 37 vs 35），`properties` 更新被 API 拒绝（Symbol/Footprint/Device 为内部维护字段）。下一轮用\"删+原位重放+逐脚重连\"处理（同封装同引脚，画图风险可控） |"
if old2 in t:
    t = t.replace(old2, new2)
old3 = "| 6 | P1 充电链路（BQ25792 + CH224Q） | ⏳ 待重画（本轮已完成选型与手册核对） |"
new3 = "| 8 | P1 充电链路（BQ25792 + CH224Q） | ⏳ 待重画（本轮已完成选型与手册核对） |"
if old3 in t:
    t = t.replace(old3, new3)
io.open(p, "w", encoding="utf-8").write(t)
print("SELECTION-V2 execution log updated")
