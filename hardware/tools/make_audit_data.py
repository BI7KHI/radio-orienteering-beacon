import json, os, subprocess, io, csv

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
W = os.path.join(ROOT, "hardware", "docs", "_work")


def load_cli(path):
    t = open(path, encoding="utf-8-sig", errors="replace").read()
    i = t.find('{"ok"')
    return json.loads(t[i:])


rows = load_cli(os.path.join(W, "_nets_std2.json"))["value"]
with open(os.path.join(W, "_nets_std2.txt"), "w", encoding="utf-8") as f:
    for r in rows:
        f.write(f"{r['name']} ({r['count']}): " + " ".join(r["pins"]) + "\n")

# BOM -> designator map
raw = open(os.path.join(ROOT, "hardware", "bom", "ARDF-Beacon-HW_BOM.csv"), "rb").read()
t = raw.decode("utf-16")
bom = list(csv.reader(io.StringIO(t), delimiter="\t"))
byref = {}
for r in bom[1:]:
    if not r or not r[0].strip().isdigit():
        continue
    refs = [x.strip() for x in r[3].split(",") if x.strip()]
    for ref in refs:
        byref[ref] = {"comment": r[2], "fp": r[4], "value": r[5], "mfr": r[6], "mfrname": r[7], "lcsc": r[8]}
json.dump(byref, open(os.path.join(W, "_bom_byref.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("nets", len(rows), "refs", len(byref))
for ref in ["R1", "R2", "R13", "R14", "R15", "R77", "R78", "R79", "R43", "R55", "R56", "R59", "R54", "R46", "R57", "R47", "R67", "R68", "R69", "R70", "R71", "R72", "R73", "R74", "R75", "R76", "R58", "R40", "R41", "R42", "R61", "R62", "R66", "R64", "R5", "R6", "R16", "R21", "R22", "R23", "R24", "R25", "R26", "R27", "R28", "R29", "R31", "R32", "R33", "R34", "R3", "R4"]:
    if ref in byref:
        print(ref, byref[ref]["comment"], byref[ref]["mfr"], byref[ref]["lcsc"])
