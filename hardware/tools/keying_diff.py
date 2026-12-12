import json

W = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work"


def load(p):
    t = open(p, encoding="utf-8-sig", errors="replace").read()
    i = t.find('{"ok"')
    return json.loads(t[i:])["value"]


new = load(W + r"\_nets_keying.json")
old = load(W + r"\_nets_std2.json")


def pm(rows):
    m = {}
    for r in rows:
        for p in r["pins"]:
            m[p] = r["name"]
    return m


nm, om = pm(new), pm(old)
print("nets", len(old), "->", len(new), "pins", len(om), "->", len(nm))
print("new single:", [r["name"] for r in new if r["count"] == 1])
print("removed pins:", sorted(set(om) - set(nm)))
print("added pins:", sorted(set(nm) - set(om)))
for r in new:
    if any(k in r["name"] for k in ["KEY", "GATE_KEY", "+PA35V", "PA_FEED", "USER"]):
        print("NET", r["name"], r["pins"])
# pins of interest
for p in ["R25.1", "R25.2", "U3.30", "Q2.1", "Q2.2", "Q2.3", "Q14.1", "Q14.2", "Q14.3", "R82.1", "R82.2", "R5.2", "C27.2", "L5.2", "SW1.2", "SW2.2", "U3.23"]:
    print(f"  {p:8s} old={om.get(p)!r} new={nm.get(p)!r}")
