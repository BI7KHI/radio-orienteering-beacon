import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_final2.json", encoding="utf-8-sig").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "single", [r["name"] for r in rows if r["count"] == 1])
print("FUSED", [p for p in m if m[p] == "FUSED_12V"])
print("Q1", [(k, m[k]) for k in m if k.startswith("Q1.")])
print("ANT", [p for p in m if m[p] == "ANT_3V5"])
print("TXF", [p for p in m if m[p] == "TX_FWD"], "TXR", [p for p in m if m[p] == "TX_REV"])
