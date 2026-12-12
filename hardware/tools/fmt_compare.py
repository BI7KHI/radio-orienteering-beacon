import json, os, re

base = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_fmtcompare"
pages = ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]


def load(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    i = t.find('{"ok"')
    if i < 0:
        return None
    try:
        return json.loads(t[i:])
    except Exception as e:
        print("parse fail", path, e)
        return None


for rev in ("old", "cur"):
    print("=== " + rev)
    for p in pages:
        d = load(os.path.join(base, rev, p + ".json"))
        if not d:
            continue
        v = d.get("value") or {}
        s = v.get("summary") or {}
        print(f"{p:12s} ok={v.get('ok')} err={s.get('error',0)} warn={s.get('warning',0)} codes={s.get('byCode')}")
