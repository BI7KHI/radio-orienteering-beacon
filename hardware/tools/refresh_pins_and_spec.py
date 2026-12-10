#!/usr/bin/env python3
"""Rebuild _pins.json (fresh, page-open coordinates) and the P6 router spec."""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
EXE = r"C:\Program Files (x86)\lceda-pro\lceda-pro.exe"
SESSION = open(os.path.join(ROOT, "hardware", "docs", "_work", "_session.txt")).read().strip()
WORK = os.path.join(ROOT, "hardware", "docs", "_work")


def items():
    out = []
    for name in sorted(os.listdir(SCH)):
        if not name.endswith(".esch2"):
            continue
        page = name[:-6]
        desig = {}
        for line in open(os.path.join(SCH, name), encoding="utf-8-sig"):
            line = line.strip()
            if not line.startswith("{"):
                continue
            head, _, body = line.partition("||")
            try:
                t = json.loads(head)
                d = json.loads(body.rstrip("|"))
            except Exception:
                continue
            if t.get("type") == "ATTR" and d.get("key") == "Designator" and d.get("value"):
                desig[d.get("parentId")] = d["value"]
        for line in open(os.path.join(SCH, name), encoding="utf-8-sig"):
            line = line.strip()
            if '"type":"COMPONENT"' not in line:
                continue
            head, _, body = line.partition("||")
            try:
                t = json.loads(head)
            except Exception:
                continue
            out.append({"page": page, "id": t["id"], "ref": desig.get(t["id"])})
    return out


def main():
    it = [x for x in items() if x.get("ref")]
    tpl = open(os.path.join(ROOT, "hardware", "tools", "dump_pins_open_tpl.js"), encoding="utf-8").read()
    js = tpl.replace("%ITEMS%", json.dumps(it, ensure_ascii=False))
    jspath = os.path.join(ROOT, "hardware", "tools", "dump_pins_open.js")
    open(jspath, "w", encoding="utf-8").write(js)
    r = subprocess.run([EXE, "invoke", "--session", SESSION, "--code-file", jspath, "--ext-uuid", "eda"],
                       capture_output=True, text=True)
    data = json.loads(r.stdout)["value"]
    json.dump(data, open(os.path.join(WORK, "_pins.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(data, open(os.path.join(WORK, "_pins_full.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("components", len(data))

    # ---- P6 spec ----
    snap = json.loads(open(os.path.join(WORK, "_nets_round4.json"), encoding="utf-8-sig").read())["value"]
    refpage = {c["ref"]: c["page"] for c in data}
    num2name = {}
    allpins = {}
    for c in data:
        if c["page"] != "P6_PA_144":
            continue
        for p in c["pins"]:
            num2name[(c["ref"], str(p["num"]))] = p["n"]
            allpins.setdefault(c["ref"], []).append(p["n"])
    nets, used = {}, set()
    U7 = {"OUT": "MOD_DRV", "IN-": "MOD_FB", "V-": "GND", "IN+": "TONE_1K", "V+": "+12V"}
    for row in snap:
        net = row["name"]
        if net == "(none)":
            continue
        for pin in row["pins"]:
            ref, _, num = pin.partition(".")
            if refpage.get(ref) != "P6_PA_144":
                continue
            if ref == "U7":
                continue
            nm = num2name.get((ref, num))
            if nm:
                nets.setdefault(net, []).append([ref, nm])
                used.add((ref, nm))
    for nm, net in U7.items():
        nets.setdefault(net, []).append(["U7", nm])
        used.add(("U7", nm))
    # duplicate pin names (e.g. four GND pins of J6) need the Nth-occurrence key that
    # route_page.py builds: GND, GND#2, GND#3, ...
    occ = {}
    for net, members in nets.items():
        out = []
        for ref, nm in members:
            k = (ref, nm)
            occ[k] = occ.get(k, 0) + 1
            out.append([ref, nm if occ[k] == 1 else "%s#%d" % (nm, occ[k])])
        nets[net] = out
    clean = {n: v for n, v in nets.items() if len(v) >= 2}
    singles = {n: v for n, v in nets.items() if len(v) == 1}
    nc = [[ref, nm] for ref, names in allpins.items() for nm in names if (ref, nm) not in used]
    spec = {"page": "P6_PA_144", "nets": clean, "nc": nc}
    json.dump(spec, open(os.path.join(ROOT, "hardware", "docs", "netlist-P6_PA_144.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("P6 nets", len(clean), "pins", sum(len(v) for v in clean.values()), "nc", len(nc), "singles", singles)
    for n in ("MOD_DRV", "MOD_FB", "TONE_1K", "GND", "+12V"):
        print(" ", n, clean.get(n))


if __name__ == "__main__":
    main()
