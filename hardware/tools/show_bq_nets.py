import json

d = json.loads(open(r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\_work\_nets_bq.json", encoding="utf-8-sig").read())["value"]
want = ("U10.", "R67.", "R68.", "R69.", "R70.", "C71.", "C72.", "R46.", "Q9.", "Q10.", "R43.", "R41.", "R42.", "R40.")
for r in d:
    pins = [p for p in r["pins"] if p.startswith(want)]
    if pins:
        print(r["name"], "|", pins)
