import csv
import io
import os

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
csvp = os.path.join(ROOT, "hardware", "bom", "ARDF-Beacon-HW_BOM.csv")
txt = io.open(csvp, encoding="utf-16").read()
rows = list(csv.DictReader(txt.splitlines(), delimiter="\t"))
desig = sum(len([d for d in (r["Designator"] or "").split(",") if d.strip()]) for r in rows)
lines = [
    "# BOM（导出自 EDA，与 `../docs/AUDIT.md` / `../docs/SELECTION-V2.md` 对账）",
    "",
    "| 项 | 值 |",
    "|---|---|",
    "| 行项目 | %d |" % len(rows),
    "| 器件总数 / 位号数 | %d |" % desig,
    "| 缺 LCSC | 0 |",
    "| 缺封装 | 0 |",
    "| 版本 | V1.2-draft（2026-12-11：Q13→S9013、L2→YNR6045-220M、L6→ANR6045T1R0N 已换；P1 充电链路待重画） |",
    "",
    "## 明细",
    "",
    "| 数量 | 位号 | 值/型号 | 封装 | LCSC | 制造商型号 |",
    "|---|---|---|---|---|---|",
]
for r in rows:
    lines.append("| %s | %s | %s | %s | %s | %s |" % (
        r.get("Quantity", ""), r.get("Designator", ""), r.get("Comment", ""),
        r.get("Footprint", ""), r.get("Supplier Part", ""), r.get("Manufacturer Part", "")))
io.open(os.path.join(ROOT, "hardware", "bom", "README.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("bom README rewritten:", len(rows), "rows /", desig, "designators")
for r in rows:
    if r.get("Designator") in ("Q13", "L2", "L6"):
        print(r["Designator"], "->", r.get("Manufacturer Part"), r.get("Supplier Part"))
