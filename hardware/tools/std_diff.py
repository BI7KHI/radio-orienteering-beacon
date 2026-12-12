import json

W = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work"


def load(p):
    t = open(p, encoding="utf-8-sig", errors="replace").read()
    i = t.find('{"ok"')
    return json.loads(t[i:])["value"]


new = load(W + r"\_nets_std5.json")
old = load(W + r"\_nets_nb6.json")
nm = {p: r["name"] for r in new for p in r["pins"]}
om = {p: r["name"] for r in old for p in r["pins"]}
print("nets", len(old), "->", len(new), "pins", len(om), "->", len(nm))
print("single new", [r["name"] for r in new if r["count"] == 1])
print("removed pins", sorted(set(om) - set(nm)))
print("added pins", sorted(set(nm) - set(om)))
diff = 0
for p in sorted(set(nm) & set(om)):
    if nm[p] != om[p]:
        diff += 1
        print("DIFF", p, om[p], "->", nm[p])
print("pin net diffs", diff)
