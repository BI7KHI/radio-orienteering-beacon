import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\SELECTION-V2.md"
t = io.open(p, encoding="utf-8").read()

old = "| 7 | U5 TPS54331DR、Q8 IRF510PBF | ⏳ `replace()` 因**符号外框尺寸偏差 >5%** 被拒（`REPLACE_REJECTED`；U5 旧符号高 50 vs 新 80，Q8 宽 37 vs 35），`properties` 更新被 API 拒绝（Symbol/Footprint/Device 为内部维护字段）。下一轮用\"删+原位重放+逐脚重连\"处理（同封装同引脚，画图风险可控） |"
new = "| 7 | U5 TPS54331DRG4→**TPS54331DR（C9865）**、Q8 IRF510→**IRF510PBF（C727603）** | ✅ 同封装同引脚的二供料，改用**业务属性更新**（只改 Supplier/Manufacturer/MPN/Datasheet，不触碰内部 Symbol/Footprint/Device 绑定）：引脚网络不变；DRC 仅剩 1 条 `ATTRMATCHCODE` 警告（二供料与库器件编号不同，属预期，不影响 BOM/贴片） |"
assert old in t, "anchor1"
t = t.replace(old, new)

old2 = "| 4 | 换料后复验 | ✅ **109 网络 / 0 单脚网 / DRC 0 / 7 页 validate 0**；BOM 已重新导出（V1.2-draft） |"
old2b = "| 6 | 换料后复验 | ✅ **109 网络 / 0 单脚网 / DRC 0 / 7 页 validate 0**；BOM 已重新导出（V1.2-draft） |"
if old2 in t:
    t = t.replace(old2, "| 4 | 首批换料后复验 | ✅ 109 网络 / 0 单脚网 / DRC 0 / 7 页 validate 0 |")
if old2b in t:
    t = t.replace(old2b, "| 6 | 换料后复验 | ✅ **109 网络 / 0 单脚网**；DRC 0 条（截至第 6 项）；BOM 已重新导出 |")

append = """

## 10. 换料完成度（2026-12-11 第 3 轮）

| 物料 | 状态 | 备注 |
|---|---|---|
| U5 TPS54331DR（C9865） | ✅ BOM 已更新 | 同封装 SOIC-8，二供料属性更新 |
| Q8 IRF510PBF（C727603） | ✅ BOM 已更新 | TO-220AB 同引脚 |
| Q13 S9013（C239009） | ✅ 已换器件 | SOT-23 |
| L2 YNR6045-220M（C341068） | ✅ 已换器件 | 22 µH / 1.8 A / 89 mΩ |
| L6 ANR6045T1R0N（C7497118） | ✅ 已换器件 | 1 µH / Isat 10 A |
| F1 1210L110/16WR（C720185） | ✅ 已换器件 | 1.1 A / 16 V |
| RT1/RT2 KNTC0603/10KJ3950（C20612968） | ✅ 已换器件 | 10 kΩ B3950 |
| 充电链路 BQ25792 + CH224Q | ⏳ 待落图 | 选型/手册/引脚表已就绪（§4） |

> 换料后网表仍为 **109 网络 / 0 单脚网**；DRC 现有 1 条 `ATTRMATCHCODE` 警告（U5/Q8 二供料），其余 0。
"""
if "换料完成度" not in t:
    t = t.rstrip() + append
io.open(p, "w", encoding="utf-8").write(t)
print("SELECTION-V2 updated")
