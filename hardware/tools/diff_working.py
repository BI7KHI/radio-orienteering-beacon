import json, os, subprocess

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
SCH = "hardware/eda/ARDF-Beacon-HW/sch/Schematic1"
PAGES = ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]


def parse_text(text):
    comps, attrs, lines = {}, {}, 0
    for line in text.splitlines():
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
            comps[t["id"]] = {"partId": d.get("partId")}
        elif t.get("type") == "ATTR":
            attrs.setdefault(d.get("parentId"), {})[d.get("key")] = d.get("value")
        elif t.get("type") == "LINE":
            lines += 1
    out = {}
    for cid, c in comps.items():
        ref = attrs.get(cid, {}).get("Designator")
        if not ref:
            continue
        out[ref] = {"partId": c["partId"], "value": attrs[cid].get("Value"), "mfr": attrs[cid].get("Manufacturer Part"), "sup": attrs[cid].get("Supplier Part")}
    return out, lines


for page in PAGES:
    old = subprocess.run(["git", "show", f"HEAD:{SCH}/{page}.esch2"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    new = open(os.path.join(ROOT, SCH, page + ".esch2"), encoding="utf-8-sig", errors="replace").read()
    oc, ol = parse_text(old)
    nc, nl = parse_text(new)
    add = sorted(set(nc) - set(oc))
    rem = sorted(set(oc) - set(nc))
    chg = [(r, oc[r], nc[r]) for r in sorted(set(oc) & set(nc)) if oc[r]["partId"] != nc[r]["partId"] or oc[r]["value"] != nc[r]["value"]]
    print(f"=== {page}: comps {len(oc)}->{len(nc)} lines {ol}->{nl} +{len(add)} -{len(rem)} ~{len(chg)}")
    for r in add:
        print("  +", r, nc[r])
    for r in rem:
        print("  -", r, oc[r])
    for r, a, b in chg:
        print("  ~", r, a, "->", b)
