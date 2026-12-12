import json
import re
import urllib.request

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
SCRIPT = ROOT + r"\hardware\tools\bom_budget.py"
src = open(SCRIPT, encoding="utf-8").read()
for c in ["C2892570"]:
    if ("'%s':" % c) in src:
        print("already priced", c)
        continue
    url = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=" + c
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    j = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
    p = j.get("result") or {}
    parts = []
    for it in (p.get("productPriceList") or []):
        if not it.get("ladder") or not it.get("productPrice"):
            continue
        parts.append("%s:%s" % (it["ladder"], round(float(it["productPrice"]) * 7.25, 4)))
    line = "    '%s': '%s'," % (c, "|".join(parts))
    src = src.replace("PRICE_LADDER = {\n", "PRICE_LADDER = {\n" + line + "\n", 1)
    open(SCRIPT, "w", encoding="utf-8").write(src)
    print("priced", c, p.get("productModel"), parts)
