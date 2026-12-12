import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_enrc.json", encoding="utf-8-sig", errors="replace").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "pins", sum(r["count"] for r in rows), "single", [(r["name"], r["pins"]) for r in rows if r["count"] == 1])
for k in ['U3.8', 'U3.3', 'R89.1', 'R89.2', 'C82.1', 'C82.2']:
    print(k, m.get(k))
for n in ['EN_RC', '+3V3']:
    print("NET", n, [p for p in m if m[p] == n])
