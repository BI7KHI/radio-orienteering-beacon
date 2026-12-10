#!/usr/bin/env python3
"""Debug why specific pins are unreachable in the maze router."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "hardware", "tools"))
import route_page as R

spec = json.load(open(os.path.join(ROOT, "hardware", "docs", "netlist-P1.json"), encoding="utf-8"))
page = spec["page"]
data = json.load(open(os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json"), encoding="utf-8-sig"))
comps, geo = {}, {}
for c in data:
    if c.get("page") != page or not c.get("ref"):
        continue
    comps[c["ref"]] = c["pins"]
    seen = {}
    for p in c["pins"]:
        n = p["n"]
        seen[n] = seen.get(n, 0) + 1
        key = n if seen[n] == 1 else "%s#%d" % (n, seen[n])
        geo[(c["ref"], key)] = (p["x"], p["y"])

pin_owner = {}
for net, members in spec["nets"].items():
    for ref, pin in members:
        if (ref, pin) in geo:
            pin_owner[R.Router.cell_static(geo[(ref, pin)])] = net

r = R.Router(comps, geo, pin_owner)
print("grid", r.w, r.h, "blocked", len(r.blocked), "owned pins", len(r.pin_owner))

for key in [("U1", "VBST"), ("C6", "1"), ("C6", "2"), ("L1", "1"), ("U1", "SW")]:
    xy = geo[key]
    c = r.cell(*xy)
    nb = [(c[0] + dx, c[1] + dy) for dx, dy in R.DIRS]
    info = []
    for n in nb:
        tags = []
        if n in r.blocked:
            tags.append("BLOCKED")
        if n in r.pin_owner and r.pin_owner[n] != "BST_5V":
            tags.append("PIN:" + str(r.pin_owner[n]))
        if not (0 <= n[0] < r.w and 0 <= n[1] < r.h):
            tags.append("OUT")
        info.append((n, ",".join(tags) or "free"))
    print(key, "xy", xy, "cell", c, "owner", r.pin_owner.get(c), "blocked?", c in r.blocked)
    for n, t in info:
        print("    ", n, t)
