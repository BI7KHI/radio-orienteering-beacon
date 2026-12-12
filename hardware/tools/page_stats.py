import json, os, collections

W = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work"
comps = json.load(open(os.path.join(W, "_comps_std.json"), encoding="utf-8"))


def load_cli(path):
    t = open(path, encoding="utf-8-sig", errors="replace").read()
    i = t.find('{"ok"')
    return json.loads(t[i:])


rows = load_cli(os.path.join(W, "_nets_std2.json"))["value"]
refpage = {}
for page, d in comps.items():
    for ref in d:
        refpage[ref] = page
page_nets = collections.defaultdict(set)
for r in rows:
    for p in r["pins"]:
        ref = p.split(".")[0]
        if ref in refpage:
            page_nets[refpage[ref]].add(r["name"])
for page in ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]:
    print(page, "comps", len(comps[page]), "nets", len(page_nets[page]))
