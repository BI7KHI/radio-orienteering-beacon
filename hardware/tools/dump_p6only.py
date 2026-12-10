import json
import os
import subprocess

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
EXE = r"C:\Program Files (x86)\lceda-pro\lceda-pro.exe"
SESSION = open(os.path.join(ROOT, "hardware", "docs", "_work", "_session.txt")).read().strip()

name = "P6_PA_144.esch2"
desig, comps = {}, []
for line in open(os.path.join(SCH, name), encoding="utf-8-sig"):
    line = line.strip()
    if not line.startswith("{"):
        continue
    head, _, body = line.partition("||")
    try:
        t = json.loads(head)
        d = json.loads(body.rstrip("|"))
    except Exception:
        continue
    if t.get("type") == "ATTR" and d.get("key") == "Designator" and d.get("value"):
        desig[d.get("parentId")] = d["value"]
    if t.get("type") == "COMPONENT":
        comps.append(t["id"])

items = [{"id": c, "ref": desig[c]} for c in comps if c in desig]
tpl = open(os.path.join(ROOT, "hardware", "tools", "dump_p6only_tpl.js"), encoding="utf-8").read()
js = tpl.replace("%ITEMS%", json.dumps(items, ensure_ascii=False))
jspath = os.path.join(ROOT, "hardware", "tools", "dump_p6only.js")
open(jspath, "w", encoding="utf-8").write(js)
print("items", len(items))

r = subprocess.run([EXE, "invoke", "--session", SESSION, "--code-file", jspath, "--ext-uuid", "eda"],
                   capture_output=True, text=True)
data = json.loads(r.stdout)["value"]
json.dump(data, open(os.path.join(ROOT, "hardware", "docs", "_work", "_pins_p6.json"), "w", encoding="utf-8"),
          ensure_ascii=False)
print("comps", len(data))
for c in data:
    if c["ref"] in ("R63", "R11", "Q7", "U7", "L13", "R12"):
        print(c["ref"], [(p["n"], p["num"], p["x"], p["y"], p["side"]) for p in c["pins"]])
