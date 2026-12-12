import json, os, collections

base = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_fmtcompare\cur"
for page in ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]:
    d = json.load(open(os.path.join(base, page + ".json"), encoding="utf-8-sig"))
    ps = d["value"]["problems"]
    c = collections.Counter((p.get("docType"), p.get("type"), p.get("field")) for p in ps)
    print("===", page, len(ps))
    for k, v in c.most_common(12):
        print("   ", k, v)
    for p in ps[:4]:
        print("    e.g.", json.dumps(p, ensure_ascii=False)[:260])
