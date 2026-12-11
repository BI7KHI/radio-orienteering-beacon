import csv
import json
import os
import re
import urllib.request

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
BOM = os.path.join(ROOT, "hardware", "bom", "ARDF-Beacon-HW_BOM.csv")
SCRIPT = os.path.join(ROOT, "hardware", "tools", "bom_budget.py")

txt = open(BOM, encoding="utf-16").read()
rows = list(csv.DictReader(txt.splitlines(), delimiter="\t"))
codes = []
for r in rows:
    c = (r.get("Supplier Part") or "").strip()
    if c.startswith("C") and c[1:].isdigit():
        codes.append(c)
src = open(SCRIPT, encoding="utf-8").read()
have = set(re.findall(r"'C\d+':", src))
missing = [c for c in codes if ("'%s':" % c) not in have]
missing = sorted(set(missing))
print("missing:", len(missing), missing)

FX = 7.25
lines = []
for c in missing:
    url = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=" + c
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        j = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
        p = j.get("result") or {}
        pl = p.get("productPriceList") or []
        if not pl:
            print("no price", c, p.get("productModel"))
            continue
        parts = []
        for it in pl:
            if not it.get("ladder") or not it.get("productPrice"):
                continue
            cny = round(float(it["productPrice"]) * FX, 4)
            parts.append("%s:%s" % (it["ladder"], cny))
        if parts:
            lines.append("    '%s': '%s'," % (c, "|".join(parts)))
            print("priced", c, p.get("productModel"), parts[:3])
    except Exception as e:
        print("ERR", c, e)

if lines:
    anchor = "PRICE_LADDER = {\n"
    if anchor in src:
        src = src.replace(anchor, anchor + "\n".join(lines) + "\n", 1)
        open(SCRIPT, "w", encoding="utf-8").write(src)
        print("patched", len(lines), "price rows")
