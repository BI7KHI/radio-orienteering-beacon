import json, sys

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_keying.json"
t = open(path, encoding="utf-8-sig", errors="replace").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
for k in (sys.argv[1:] or ["R5.1", "C27.1", "Q2.1", "Q14.3", "U3.30", "R25.1"]):
    print(k, m.get(k))
