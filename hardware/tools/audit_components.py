import json
import os
import sys

PATH = r"hardware/eda/ARDF-Beacon-HW/sch/Schematic1/P1_BMS.esch2"
KEYS = ("Designator", "Device", "Supplier Part", "Footprint", "Name", "Value",
        "Part Number", "Manufacturer", "LCSC Part")

rows = []
comps = {}
for ln in open(PATH, encoding="utf-8-sig"):
    ln = ln.strip()
    if not ln.startswith("{"):
        continue
    head, _, body = ln.partition("||")
    try:
        t = json.loads(head)
        d = json.loads(body.rstrip("|")) if body else {}
    except Exception:
        continue
    if t.get("type") == "COMPONENT":
        comps[t["id"]] = {"id": t["id"], "attrs": {}}
    elif t.get("type") == "ATTR" and d.get("parentId") in comps:
        k = d.get("key")
        if k in KEYS:
            comps[d["parentId"]]["attrs"][k] = d.get("value")

rows = sorted(comps.values(), key=lambda c: (c["attrs"].get("Designator") or "zzz", c["id"]))
print("%-6s %-28s %-12s %-34s %s" % ("REF", "DEVICE", "LCSC", "FOOTPRINT", "VALUE"))
no_ref, no_fp, no_device = [], [], []
for c in rows:
    a = c["attrs"]
    ref = a.get("Designator") or ""
    dev = a.get("Device") or a.get("Name") or ""
    lcsc = a.get("Supplier Part") or a.get("LCSC Part") or ""
    fp = a.get("Footprint") or ""
    val = a.get("Value") or ""
    print("%-6s %-28s %-12s %-34s %s" % (ref or "(!)", dev[:28], lcsc, fp[:34], val[:20]))
    if not ref:
        no_ref.append(c["id"])
    if not fp:
        no_fp.append(ref or c["id"])
    if not dev:
        no_device.append(ref or c["id"])

print()
print("TOTAL components:", len(rows))
print("no designator  :", no_ref)
print("no footprint   :", no_fp)
print("no device name :", no_device)
