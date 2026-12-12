import json, os, sys

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
pages = sys.argv[1:] or ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]
for page in pages:
    print("=====", page)
    for line in open(os.path.join(SCH, page + ".esch2"), encoding="utf-8-sig"):
        line = line.strip()
        if '"type":"TEXT"' not in line:
            continue
        head, _, body = line.partition("||")
        try:
            t = json.loads(head)
            d = json.loads(body.rstrip("|"))
        except Exception:
            continue
        s = d.get("content") or d.get("text") or d.get("value")
        if s:
            print(" -", str(s).replace("\n", " / ")[:300])
