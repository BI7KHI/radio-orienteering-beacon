#!/usr/bin/env python3
"""Build the P6 router spec from the P6-only pin dump and the pre-corruption netlist.
Fixes applied on top of the snapshot:
  * U7 was replaced (TLV9061 -> TLV9301): map its 5 pins by NAME.
  * R11.2 belongs to Q7_GATE (gate series resistor), not MOD_FB.
"""
import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, "hardware", "docs", "_work")
PINS_P6 = os.path.join(WORK, "_pins_p6.json")
PINS = os.path.join(WORK, "_pins.json")
SNAP = os.path.join(WORK, "_nets_round4.json")
OUT = os.path.join(ROOT, "hardware", "docs", "netlist-P6_PA_144.json")

data = json.loads(open(PINS_P6, encoding="utf-8-sig").read())
json.dump(data, open(PINS, "w", encoding="utf-8"), ensure_ascii=False)
snap = json.loads(open(SNAP, encoding="utf-8-sig").read())["value"]

num2name, allpins = {}, {}
for c in data:
    for p in c["pins"]:
        num2name[(c["ref"], str(p["num"]))] = p["n"]
        allpins.setdefault(c["ref"], []).append(p["n"])

U7 = {"OUT": "MOD_DRV", "IN-": "MOD_FB", "V-": "GND", "IN+": "TONE_1K", "V+": "+12V"}
U7 = {"OUT": "MOD_DRV", "-IN": "MOD_FB", "V-": "GND", "+IN": "TONE_1K", "V+": "+12V"}
nets, used = {}, set()
for row in snap:
    net = row["name"]
    if net == "(none)":
        continue
    for pin in row["pins"]:
        ref, _, num = pin.partition(".")
        if ref not in allpins:
            continue          # not on P6
        if ref == "U7":
            continue
        if ref == "R11" and num == "2":
            tgt = "Q7_GATE"   # gate series resistor belongs to the gate node
        else:
            tgt = net
        nm = num2name.get((ref, num))
        if nm:
            nets.setdefault(tgt, []).append([ref, nm])
            used.add((ref, nm))
for nm, net in U7.items():
    nets.setdefault(net, []).append(["U7", nm])
    used.add(("U7", nm))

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
json.dump({"page": "P6_PA_144", "nets": clean, "nc": nc}, open(OUT, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("nets", len(clean), "pins", sum(len(v) for v in clean.values()), "nc", len(nc))
print("singles", singles)
for n in ("MOD_DRV", "MOD_FB", "Q7_GATE", "TONE_1K", "GND", "+12V"):
    print(" ", n, clean.get(n))
