import json, os

W = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work"


def load_cli(path):
    t = open(path, encoding="utf-8-sig", errors="replace").read()
    i = t.find('{"ok"')
    return json.loads(t[i:])


def pinmap(rows):
    m = {}
    for r in rows:
        for p in r["pins"]:
            m[p] = r["name"]
    return m


new = load_cli(os.path.join(W, "_nets_std2.json"))["value"]
old = load_cli(os.path.join(W, "_nets_rename.json"))["value"]
nm, om = pinmap(new), pinmap(old)
print("nets new/old:", len(new), len(old))
print("pins new/old:", len(nm), len(om))
print("single new:", [r["name"] for r in new if r["count"] == 1])
print("single old:", [r["name"] for r in old if r["count"] == 1])
diff = 0
for pin in sorted(set(nm) | set(om)):
    if nm.get(pin) != om.get(pin):
        diff += 1
        print(f"  {pin:22s} {om.get(pin)!r} -> {nm.get(pin)!r}")
print("pin net differences:", diff)
# net-level pin set diff
nset = {r["name"]: set(r["pins"]) for r in new}
oset = {r["name"]: set(r["pins"]) for r in old}
for n in sorted(set(nset) | set(oset)):
    a, b = oset.get(n, set()), nset.get(n, set())
    if a != b:
        print(f"NET {n}: -{sorted(a-b)} +{sorted(b-a)}")
