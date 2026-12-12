import json

path = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\eda\ARDF-Beacon-HW\sch\Schematic1\P5_PA_3V5.esch2"
for line in open(path, encoding="utf-8-sig"):
    if '"type":"TEXT"' not in line:
        continue
    head, _, body = line.partition("||")
    try:
        t = json.loads(head)
        d = json.loads(body.rstrip("|"))
    except Exception:
        continue
    v = d.get("value") or ""
    if any(k in v for k in ["TPS54331", "PA power control", "PA RAIL"]):
        print(t["id"], d.get("x"), d.get("y"), v[:160])
