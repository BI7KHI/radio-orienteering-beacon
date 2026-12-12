import json, re

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\eda\ARDF-Beacon-HW\sch\Schematic1\P5_PA_3V5.esch2"
# map designator->component id and attrs
comp = {}
attrs = {}
for line in open(p, encoding="utf-8-sig"):
    if '"type":"COMPONENT"' in line or '"type":"ATTR"' in line:
        head, _, body = line.partition("||")
        try:
            t = json.loads(head); d = json.loads(body.rstrip("|"))
        except Exception:
            continue
        if t.get("type") == "COMPONENT":
            comp[t["id"]] = d
        elif d.get("key") in ("Designator", "Name", "DeviceName", "Supplier Part", "Manufacturer Part"):
            attrs.setdefault(d.get("parentId"), {})[d.get("key")] = d.get("value")
for cid, d in comp.items():
    ref = attrs.get(cid, {}).get("Designator")
    if ref in ("R64", "R14", "R15", "R6", "C79", "C80", "R84"):
        print(ref, cid, "partId=", d.get("partId"), "attrs=", {k: attrs[cid].get(k) for k in ("Name", "DeviceName", "Supplier Part", "Manufacturer Part")})
