import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_p6.json", encoding="utf-8-sig").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "single", [r["name"] for r in rows if r["count"] == 1])
for n in ["FUSED_12V", "+12V", "ANT_3V5", "TX_FWD", "TX_REV", "FWD_DET", "REV_DET"]:
    print("NET", n, [p for p in m if m[p] == n])
for ref in ["Q1", "D2", "R64", "R66", "R87", "R88", "D7", "U8", "U9"]:
    print(ref, [(k, m[k]) for k in sorted(m) if k.split(".")[0] == ref])
