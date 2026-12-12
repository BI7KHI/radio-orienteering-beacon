import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_novswr.json", encoding="utf-8-sig", errors="replace").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "pins", sum(r["count"] for r in rows), "single", [(r["name"], r["pins"]) for r in rows if r["count"] == 1])
for k in ['U3.5', 'U3.13', 'U8.1', 'U9.1', 'D4.1', 'D5.1', 'R64.1', 'R87.1', 'R66.1', 'R88.1']:
    print(k, m.get(k, "MISSING"))
for n in ['ANT_3V5', 'TX_FWD', 'TX_REV', 'FWD_DET', 'REV_DET', 'ADC_VSWR_FWD', 'ADC_VSWR_REV']:
    print("NET", n, [p for p in m if m[p] == n])
