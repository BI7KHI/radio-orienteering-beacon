#!/usr/bin/env python3
"""Build hardware/docs/netlist-P6_PA_144.json (route_page.py spec) from the pre-corruption
netlist snapshot + fresh pin geometry.  U7 was replaced (TLV9061 -> TLV9301), so its five
pins are mapped by pin NAME instead of by snapshot pin number."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PINS = os.path.join(ROOT, "hardware", "docs", "_work", "_pins_full.json")
SNAP = os.path.join(ROOT, "hardware", "docs", "_work", "_nets_round4.json")
OUT = os.path.join(ROOT, "hardware", "docs", "netlist-P6_PA_144.json")
PAGE = "P6_PA_144"
U7_BY_NAME = {"OUT": "MOD_DRV", "IN-": "MOD_FB", "V-": "GND", "IN+": "TONE_1K", "V+": "+12V"}

data = json.loads(open(PINS, encoding="utf-8-sig").read())
snap = json.loads(open(SNAP, encoding="utf-8-sig").read())["value"]

refpage = {c["ref"]: c["page"] for c in data}
num2name = {}
for c in data:
    for p in c["pins"]:
        num2name[(c["ref"], str(p["num"]))] = p["n"]

nets = {}
for row in snap:
    net = row["name"]
    if net == "(none)":
        continue
    for pin in row["pins"]:
        ref, _, num = pin.partition(".")
        if refpage.get(ref) != PAGE:
            continue
        if ref == "U7":
            continue
        nm = num2name.get((ref, num))
        if nm:
            nets.setdefault(net, []).append([ref, nm])
for nm, net in U7_BY_NAME.items():
    nets.setdefault(net, []).append(["U7", nm])

# merge duplicate pin/name pairs and drop single-pin nets
clean = {}
for net, members in nets.items():
    seen = []
    for m in members:
        if m not in seen:
            seen.append(m)
    if len(seen) >= 2:
        clean[net] = seen

json.dump({"page": PAGE, "nets": clean}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("nets", len(clean), "pins", sum(len(v) for v in clean.values()))
for n in ("MOD_DRV", "MOD_FB", "TONE_1K", "GND", "+12V", "$5N2154", "$5N2155", "$5N2156"):
    print(n, clean.get(n))
