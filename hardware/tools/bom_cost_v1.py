#!/usr/bin/env python3
"""Cost the v1.0 BOM and write hardware/bom/BOM-COSTED.csv.

Prices: LCSC 10-100 pcs tier in CNY from the 2026-12-11 scrape, or a fresh LCSC
API pull (USD x 7.25) for parts added later.  C2980800 (C81) is not orderable and
is costed as its identical MPN C15850.
"""
import csv
import io
import json
import os

TMP = os.path.expandvars(r"%TEMP%\ardf-audit")
BOM = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\bom\ARDF-Beacon-HW_BOM.csv"
OLD = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\bom\BOM-COSTED.csv"
FETCH = os.path.join(TMP, "prices_new.json")
SUB = {"C2980800": "C15850"}

CAP = {"C14663", "C440198", "C45783", "C15849", "C15850", "C126545", "C97876",
       "C710889", "C19103847", "C6119899", "C21122", "C77390", "C2180850",
       "C1779", "C1588", "C1622", "C161179"}
RES = {"C25804", "C25803", "C23162", "C31850", "C25950", "C96347", "C4285948",
       "C203424", "C269696", "C21190", "C844840", "C601097", "C144677",
       "C844929", "C22775", "C325663", "C114622", "C269705", "C269525",
       "C325593", "C601102", "C20612968", "C52205399", "C23206"}
IND = {"C7497118", "C42380241", "C135300", "C42380227"}
IC = {"C90061", "C2891839", "C2662807", "C524784", "C2876946", "C2862876",
      "C46061833", "C22427496"}
MODULE = {"C9900340103", "C9900004566"}
DISC = {"C357961", "C2943878", "C113998", "C2892570", "C727158", "C727603",
        "C155348", "C239009"}
CONN = {"C124375", "C2691448", "C41416668", "C2932680", "C2765186"}
STRUCT = {"C9900012728", "C9900001788", "C7466756", "C2837531", "C22355741", "C207048"}


def category(key):
    for name, group in (("电容", CAP), ("电阻", RES), ("电感", IND), ("IC", IC),
                        ("模块", MODULE), ("分立器件", DISC), ("连接器", CONN),
                        ("结构件", STRUCT)):
        if key in group:
            return name
    return "其他"


raw = open(BOM, "rb").read().decode("utf-16")
rows = list(csv.DictReader(io.StringIO(raw), delimiter="\t"))
old = {r["LCSC"].strip(): r for r in csv.DictReader(open(OLD, encoding="utf-8-sig"))}
fetch = json.load(open(FETCH, encoding="utf-8"))


def pick(ladder):
    ok = [(q, p) for q, p in ladder if q <= 100]
    q, p = max(ok) if ok else min(ladder, key=lambda x: x[0])
    return q, p


out, total = [], 0.0
for r in rows:
    lcsc = (r.get("Supplier Part") or "").strip()
    key = SUB.get(lcsc, lcsc)
    qty = int(r.get("Quantity") or 0)
    unit, src = None, ""
    if key in fetch and fetch[key].get("cny"):
        q, unit = pick(fetch[key]["cny"])
        src = f"LCSC {q}+ USDx7.25"
    elif key in old:
        unit = float(old[key]["UnitPriceCNY"])
        src = "LCSC阶梯价 2026-12-11"
    if lcsc in SUB:
        src += "（按C15850计价）"
    ext = round(unit * qty, 4) if unit is not None else None
    out.append({
        "category": category(key), "comment": r.get("Comment", ""),
        "designator": r.get("Designator", ""), "qty": qty, "lcsc": lcsc,
        "mpn": r.get("Manufacturer Part", ""), "mfr": r.get("Manufacturer", ""),
        "footprint": r.get("Footprint", ""), "unit": unit, "ext": ext, "src": src,
    })
    if unit is not None:
        total += ext

with open(os.path.join(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\bom",
                       "BOM-COSTED.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["No", "Category", "Comment", "Designator", "Qty", "LCSC", "MPN",
                "UnitPriceCNY", "ExtPriceCNY", "PriceSource", "Footprint"])
    for i, x in enumerate(out, 1):
        w.writerow([i, x["category"], x["comment"], x["designator"], x["qty"],
                    x["lcsc"], x["mpn"],
                    "" if x["unit"] is None else f"{x['unit']:.4f}",
                    "" if x["ext"] is None else f"{x['ext']:.4f}",
                    x["src"], x["footprint"]])

json.dump(out, open(os.path.join(TMP, "bom_costed_final.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("rows", len(out), "designators", sum(x["qty"] for x in out),
      "priced", sum(1 for x in out if x["unit"] is not None),
      "total CNY", round(total, 2))
by = {}
for x in out:
    if x["ext"] is not None:
        by[x["category"]] = by.get(x["category"], 0) + x["ext"]
for k, v in sorted(by.items(), key=lambda kv: -kv[1]):
    print(f"  {k:<8} {v:9.2f}  {v / total * 100:5.1f}%")
print("\ntop cost drivers:")
for x in sorted([x for x in out if x["ext"]], key=lambda x: -x["ext"])[:12]:
    print(f"  {x['ext']:7.2f}  {x['qty']:>2}x {x['comment'][:24]:<26} {x['lcsc']}")
missing = [x for x in out if x["unit"] is None]
print("missing:", [(m["lcsc"], m["designator"]) for m in missing])
