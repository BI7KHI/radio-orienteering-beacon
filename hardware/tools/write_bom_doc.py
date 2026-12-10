#!/usr/bin/env python3
"""Write hardware/bom/README.md from the exported BOM CSV."""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV = os.path.join(ROOT, "hardware", "bom", "ARDF-Beacon-HW_BOM.csv")
OUT = os.path.join(ROOT, "hardware", "bom", "README.md")

raw = open(CSV, "rb").read()
enc = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
rows = list(csv.DictReader(open(CSV, encoding=enc), delimiter="\t"))

qty = sum(int(r["Quantity"]) for r in rows)
refs = []
for r in rows:
    refs += [x.strip() for x in (r["Designator"] or "").split(",") if x.strip()]
missing_lcsc = sum(1 for r in rows if not r.get("Supplier Part"))
pseudo = sum(1 for r in rows if str(r.get("Supplier Part", "")).startswith("C99"))
missing_fp = sum(1 for r in rows if not r.get("Footprint"))

L = ["# BOM（导出自 EDA，与 `../docs/AUDIT.md` 对账）", ""]
L.append("| 项 | 值 |")
L.append("|---|---|")
L.append("| 行项目 | %d |" % len(rows))
L.append("| 器件总数 | %d |" % qty)
L.append("| 位号数 | %d |" % len(refs))
L.append("| 缺 LCSC | %d |" % missing_lcsc)
L.append("| 伪编号（C99xxx） | %d |" % pseudo)
L.append("| 缺封装 | %d |" % missing_fp)
L.append("")
L.append("## 明细")
L.append("")
L.append("| 数量 | 位号 | 值 | 封装 | LCSC | 制造商型号 |")
L.append("|---|---|---|---|---|---|")
for r in rows:
    L.append("| %s | %s | %s | %s | %s | %s |" % (
        r["Quantity"], r["Designator"], r.get("Value", ""), r.get("Footprint", ""),
        r.get("Supplier Part", ""), r.get("Manufacturer Part", "")))

open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("rows=%d qty=%d refs=%d pseudo=%d -> %s" % (len(rows), qty, len(refs), pseudo, OUT))
