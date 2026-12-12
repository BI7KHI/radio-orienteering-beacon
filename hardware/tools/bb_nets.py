import json

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_bb.json"
t = open(p, encoding="utf-8-sig", errors="replace").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {pin: r["name"] for r in rows for pin in r["pins"]}
print("nets", len(rows), "single", [r["name"] for r in rows if r["count"] == 1])
for r in rows:
    if r["name"] in ("+12V", "+PA35V", "VOUT_BB", "SW1_BB", "SW2_BB", "BT1_BB", "BT2_BB", "VCC_BB", "EN_BB", "FSW_BB", "COMP_35", "FB_35", "T5", "T1", "T7"):
        print("NET", r["name"], r["pins"])
for ref in ["U21", "L13", "C81", "C77", "C78", "C79", "C80", "R83", "R84", "R85", "R86", "R14", "R15", "R6", "C24", "C19", "C20", "C25", "C15", "C16"]:
    pins = sorted([k for k in m if k.split('.')[0] == ref], key=lambda s: s)
    print(ref, [(x, m[x]) for x in pins])
