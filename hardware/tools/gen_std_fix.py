import json

PATH = r"hardware/eda/ARDF-Beacon-HW/sch/Schematic1/P1_BMS.esch2"
comps, attrs = {}, {}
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
        comps[t["id"]] = d
    if t.get("type") == "ATTR" and d.get("parentId") in comps:
        attrs.setdefault(d["parentId"], {})[d.get("key")] = d.get("value")

ref2id = {}
for cid, a in attrs.items():
    r = a.get("Designator")
    if r:
        ref2id[r] = cid

# ---- standardisation targets (ref -> correct LCSC) ----
rebind = {
    "C7": "C14663", "C8": "C14663", "C48": "C14663", "C43": "C14663",
    "C44": "C14663", "C46": "C14663", "C47": "C14663",
    "R46": "C25803", "R47": "C25803", "R50": "C25803",   # 10k, not 100k
    "R41": "C4046643",                                     # 100R 0603, matches R40/R42
    "J11": "C124375",
}
# ---- unconnected IP2368 pins that must be marked no-connect ----
nc_pins = {"U11": [1, 3, 6, 7, 31, 44, 45, 48]}
# ---- stale net flags to delete (net renamed USB_VBUS -> VBUS) ----
del_ids = [cid for cid, a in attrs.items()
           if not a.get("Designator") and a.get("Name") == "USB_VBUS"]

spec = {
    "rebind": [[ref2id[r], lcsc, r] for r, lcsc in rebind.items() if r in ref2id],
    "nc": [[ref2id[r], pins] for r, pins in nc_pins.items() if r in ref2id],
    "delete": del_ids,
}
missing = [r for r in list(rebind) + list(nc_pins) if r not in ref2id]
open(r"hardware/docs/_work/_std_spec.json", "w", encoding="utf-8").write(
    json.dumps(spec, ensure_ascii=False, indent=1))
print("rebind:", len(spec["rebind"]), "nc:", len(spec["nc"]), "delete:", len(del_ids))
print("missing refs:", missing)
print("delete ids:", del_ids)
