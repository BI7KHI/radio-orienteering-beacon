import json

d = json.loads(open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_p1_bq.json", encoding="utf-8-sig").read())["value"]
for ref in ("U10", "Q10", "R46"):
    print("==", ref)
    for p in d["pins"][ref]:
        print("  ", p)
print("== wires", len(d["wires"]))
want = {"BAT_B+", "SENSE", "BAT_B-", "$7N1832", "NTC_TS", "GND"}
for w in d["wires"]:
    if w["net"] in want:
        print(w["net"], w["line"])
