import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\SELECTION-V2.md"
t = io.open(p, encoding="utf-8").read()
marker = "| 充电链路 BQ25792 + CH224Q | ⏳ 待落图 | 选型/手册/引脚表已就绪（§4） |"
new = "| 充电链路 BQ25792 + CH224Q | ⏳ 待落图 | **已出重画方案 `P1-REWORK-PLAN.md`**（引脚级连接表、新料号、验收步骤）；下一轮执行 |"
if marker in t:
    t = t.replace(marker, new)
else:
    t = t.rstrip() + "\n\n> 重画方案见 **`hardware/docs/P1-REWORK-PLAN.md`**（BQ25792 逐脚连接、CH224Q 连接、J10/USB 隔离、验收步骤）。\n"
io.open(p, "w", encoding="utf-8").write(t)
print("SELECTION-V2 linked to P1-REWORK-PLAN")
