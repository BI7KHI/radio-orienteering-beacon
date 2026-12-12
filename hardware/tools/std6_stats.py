import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_std6.json", encoding="utf-8-sig", errors="replace").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
print("nets", len(rows), "pins", sum(r["count"] for r in rows), "single", [r["name"] for r in rows if r["count"] == 1], "none", sum(1 for r in rows for p in r["pins"] if p.endswith(".(none)") or "(none)" in p))
