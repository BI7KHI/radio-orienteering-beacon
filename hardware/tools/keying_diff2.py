import json

W = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work"


def load(p):
    t = open(p, encoding="utf-8-sig", errors="replace").read()
    i = t.find('{"ok"')
    return json.loads(t[i:])["value"]


new = load(W + r"\_nets_keying2.json")
old = load(W + r"\_nets_std2.json")
nm = {p: r["name"] for r in new for p in r["pins"]}
om = {p: r["name"] for r in old for p in r["pins"]}
print("nets", len(old), "->", len(new), "pins", len(om), "->", len(nm))
print("single:", [r["name"] for r in new if r["count"] == 1])
for r in new:
    if any(k in r["name"] for k in ["KEY", "GATE_KEY", "+PA35V", "PA_FEED"]):
        print("NET", r["name"], r["pins"])
for p in ["R5.1", "C27.1", "Q2.1", "Q14.3", "U3.30", "R25.1", "R25.2", "Q14.1", "R82.1"]:
    print(f"  {p:8s} {om.get(p)!r} -> {nm.get(p)!r}")
