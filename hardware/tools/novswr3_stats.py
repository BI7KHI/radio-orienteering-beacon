import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_novswr3.json", encoding="utf-8-sig", errors="replace").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "pins", sum(r["count"] for r in rows), "single", [(r["name"], r["pins"]) for r in rows if r["count"] == 1])
for k in ['U3.5', 'U3.13', 'HS1.1', 'HS1.2', 'Q8.2', 'J7.5', 'D7.1', 'L4.2']:
    print(k, m.get(k))
for n in ['ANT_3V5', 'GND']:
    if n == 'GND':
        print("GND pins", sum(1 for p in m if m[p] == 'GND'))
    else:
        print("NET", n, [p for p in m if m[p] == n])
