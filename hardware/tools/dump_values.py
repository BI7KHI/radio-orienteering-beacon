import json, os, collections

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
PAGES = ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]


def parse(path):
    comps, attrs = {}, {}
    for line in open(path, encoding="utf-8-sig"):
        line = line.strip()
        if not line.startswith("{"):
            continue
        head, _, body = line.partition("||")
        try:
            t = json.loads(head)
            d = json.loads(body.rstrip("|"))
        except Exception:
            continue
        if t.get("type") == "COMPONENT":
            comps[t["id"]] = {"partId": d.get("partId"), "x": d.get("x"), "y": d.get("y")}
        elif t.get("type") == "ATTR":
            attrs.setdefault(d.get("parentId"), {})[d.get("key")] = d.get("value")
    out = {}
    for cid, c in comps.items():
        a = attrs.get(cid, {})
        ref = a.get("Designator")
        if not ref:
            continue
        out[ref] = {
            "value": a.get("Value"),
            "part": c["partId"],
            "device": a.get("DeviceName"),
            "fp": a.get("Footprint") or a.get("Footprints"),
            "x": c["x"], "y": c["y"],
        }
    return out


allv = {}
for page in PAGES:
    v = parse(os.path.join(SCH, page + ".esch2"))
    allv[page] = v
    print(f"=== {page} ({len(v)} comps)")
    for ref in sorted(v, key=lambda r: (r.rstrip("0123456789"), int("0" + r[len(r.rstrip("0123456789")):]) if r[len(r.rstrip("0123456789")):].isdigit() else 0)):
        c = v[ref]
        print(f"  {ref:6s} {str(c['value']):22s} {str(c['part']):28s} fp={str(c['fp'])[:40]}")

json.dump(allv, open(os.path.join(ROOT, "hardware", "docs", "_work", "_comps_std.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
