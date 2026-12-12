import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_nb.json", encoding="utf-8-sig").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "single", [r["name"] for r in rows if r["count"] == 1])
for ref in ["C13", "C28", "C26", "L20", "F1", "D10", "R89", "C82", "R90", "C83", "C84", "U3", "Y1"]:
    print(ref, [(k, m[k]) for k in sorted(m) if k.split(".")[0] == ref])
print("GND count", sum(1 for p in m if m[p] == "GND"))
print("EN", [(k, m[k]) for k in m if m[k] == "EN_RC"])
