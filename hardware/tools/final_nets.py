import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_final.json", encoding="utf-8-sig").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "single", [r["name"] for r in rows if r["count"] == 1])
for n in ["FUSED_12V", "ANT_3V5", "TX_FWD", "TX_REV", "+12V", "+PA35V"]:
    print("NET", n, [p for p in m if m[p] == n])
print("Q1", [(k, m[k]) for k in sorted(m) if k.startswith("Q1.")])
