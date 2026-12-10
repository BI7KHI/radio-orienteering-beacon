import json

def load(path):
    comps, attrs, groups, net_of = {}, {}, {}, {}
    for ln in open(path, encoding="utf-8-sig"):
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
        elif t.get("type") == "ATTR" and d.get("parentId") in comps:
            attrs.setdefault(d["parentId"], {})[d.get("key")] = d.get("value")
        elif t.get("type") == "ATTR" and d.get("key") == "NET" and d.get("parentId"):
            net_of[d["parentId"]] = d.get("value")
        elif t.get("type") == "LINE" and d.get("lineGroup"):
            groups.setdefault(d["lineGroup"], []).append(
                (d["startX"], d["startY"], d["endX"], d["endY"]))
    return comps, attrs, groups, net_of


P1 = r"hardware/eda/ARDF-Beacon-HW/sch/Schematic1/P1_BMS.esch2"
P2 = r"hardware/eda/ARDF-Beacon-HW/sch/Schematic1/P2_Power.esch2"

c1, a1, g1, n1 = load(P1)
c2, a2, g2, n2 = load(P2)

# --- P1: the wire joining J11.1 (575,335) and Q11.D (575,320), currently +12V
del_p1 = []
for g, segs in g1.items():
    for s in segs:
        if {s[:2], s[2:]} == {(575, 335), (575, 320)}:
            del_p1.append(g)
# --- P2: F1.1 stub (125,400)-(85,400), currently +12V
del_p2 = []
for g, segs in g2.items():
    for s in segs:
        if {s[:2], s[2:]} == {(125, 400), (85, 400)}:
            del_p2.append(g)

f1_id = next((cid for cid, a in a2.items() if a.get("Designator") == "F1"),
             next((cid for cid in c2 if c2[cid].get("partId", "").startswith("JK-SMD")), None))
q1_id = next((cid for cid, a in a2.items() if a.get("Designator") == "Q1"), None)

spec = {
    "p1": {"delete": sorted(set(del_p1)),
           "adds": [{"net": "+12V_IN", "line": [[575, 335], [575, 320]]}]},
    "p2": {"delete": sorted(set(del_p2)),
           "adds": [{"net": "+12V_IN", "line": [[125, 400], [85, 400]]}]},
    "f1": f1_id, "f1_lcsc": "C9900015772",
    "d2": {"lcsc": "C541637", "x": 215, "y": 455, "rotation": 90, "designator": "D2",
           "stubs": [{"net": "GND", "line": [[215, 435], [235, 435]]},
                     {"net": "FUSED_12V", "line": [[215, 475], [235, 475]]}]},
}
open(r"hardware/docs/_work/_prot_spec.json", "w", encoding="utf-8").write(
    json.dumps(spec, ensure_ascii=False, indent=1))
print("P1 delete:", spec["p1"]["delete"], "P2 delete:", spec["p2"]["delete"])
print("F1 id:", f1_id, "Q1 id:", q1_id)
