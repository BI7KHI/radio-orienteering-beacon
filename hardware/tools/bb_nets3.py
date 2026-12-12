import json

t = open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_bb3.json", encoding="utf-8-sig").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
m = {p: r["name"] for r in rows for p in r["pins"]}
print("nets", len(rows), "single", [r["name"] for r in rows if r["count"] == 1])
for n in ["+12V", "+PA35V", "VOUT_BB", "SW1_BB", "SW2_BB", "BT1_BB", "BT2_BB", "VCC_BB", "EN_BB", "FSW_BB", "COMP_35", "FB_35", "GATE_KEY", "KEY_PA"]:
    print("NET", n, [p for p in m if m[p] == n])
print("none newblock", [(p, m[p]) for p in m if m[p] == "(none)" and p.split(".")[0] in ["U21", "L13", "C81", "C77", "C78", "C79", "C80", "R83", "R84", "R85", "R86", "C20", "C25", "Q14"]])
for ref in ["C20", "C25", "Q14"]:
    print(ref, [(k, m[k]) for k in sorted(m) if k.split(".")[0] == ref])
