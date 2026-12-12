import json, os

for rev in ("old2", "cur"):
    base = os.path.join(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_fmtcompare", rev)
    print("===", rev)
    for p in ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]:
        d = json.load(open(os.path.join(base, p + ".json"), encoding="utf-8-sig"))
        v = d.get("value") or {}
        s = v.get("summary") or {}
        print(f"{p:12s} ok={v.get('ok')} err={s.get('error',0)} warn={s.get('warning',0)} {s.get('byCode')}")
