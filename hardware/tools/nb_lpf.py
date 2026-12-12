import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_nb.json", encoding="utf-8-sig").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
for ref in ["L6", "L12", "L3", "L7", "L4", "C13", "C28", "C29", "C14"]:
    print(ref, [(k, m[k]) for k in sorted(m) if k.split(".")[0] == ref])
for r in rows:
    if r["name"] in ("LPF1", "LPF2", "LPF3", "LPF4") or "LPF" in r["name"]:
        print("NET", r["name"], r["pins"])
