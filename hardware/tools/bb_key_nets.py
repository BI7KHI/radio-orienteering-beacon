import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_bb2.json", encoding="utf-8-sig").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
for ref in ["Q2", "Q14", "R5", "C27", "R82", "R25", "U3"]:
    print(ref, [(k, m[k]) for k in sorted(m) if k.split(".")[0] == ref])
print("none Q/R", [(k, m[k]) for k in m if m[k] == "(none)" and k.split(".")[0] in ("Q2", "Q14", "R5", "C27", "R82")])
