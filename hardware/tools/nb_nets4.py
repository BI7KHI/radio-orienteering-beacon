import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_nb4.json", encoding="utf-8-sig").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "single", [r["name"] for r in rows if r["count"] == 1])
for k in ['U3.30', 'U3.8', 'R25.1', 'R25.2', 'C13.1', 'C13.2', 'C28.1', 'C28.2', 'L6.2', 'L12.1', 'L3.2', 'L7.1', 'D10.1', 'D10.2', 'R90.1', 'R90.2', 'C83.2', 'C84.2', 'F1.1', 'F1.2', 'L20.1', 'L20.2']:
    print(k, m.get(k))
