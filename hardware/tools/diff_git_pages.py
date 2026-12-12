#!/usr/bin/env python3
"""Compare components of .esch2 at two git revisions (default HEAD~1..HEAD).

Reports per designator: added / removed / partId changed / value changed.
Used to review human edits (gate in skill section 22) without opening EDA.
"""
import json
import subprocess
import sys

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
SCH = "hardware/eda/ARDF-Beacon-HW/sch/Schematic1"
PAGES = ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]
OLD = sys.argv[1] if len(sys.argv) > 1 else "HEAD~1"
NEW = sys.argv[2] if len(sys.argv) > 2 else "HEAD"


def show(rev, page):
    p = subprocess.run(["git", "show", f"{rev}:{SCH}/{page}.esch2"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        return None
    return p.stdout


def parse(text):
    comps = {}
    attrs = {}
    lines = 0
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        head, _, body = line.partition("||")
        try:
            t = json.loads(head)
            d = json.loads(body.rstrip("|"))
        except Exception:
            continue
        ty = t.get("type")
        if ty == "COMPONENT":
            comps[t["id"]] = {"partId": d.get("partId"), "x": d.get("x"), "y": d.get("y")}
        elif ty == "ATTR":
            k = d.get("key")
            if k in ("Designator", "Value", "DeviceName", "Name", "SupplierPart", "Manufacturer"):
                attrs.setdefault(d.get("parentId"), {})[k] = d.get("value")
        elif ty == "LINE":
            lines += 1
    out = {}
    for cid, c in comps.items():
        a = attrs.get(cid, {})
        ref = a.get("Designator")
        if not ref:
            continue
        out[ref] = {
            "partId": c["partId"],
            "value": a.get("Value"),
            "device": a.get("DeviceName"),
            "x": c["x"], "y": c["y"],
        }
    return out, lines


def main():
    total = 0
    for page in PAGES:
        o = show(OLD, page)
        n = show(NEW, page)
        if o is None or n is None:
            print(f"[{page}] missing at {OLD if o is None else NEW}")
            continue
        oc, ol = parse(o)
        nc, nl = parse(n)
        add = sorted(set(nc) - set(oc))
        rem = sorted(set(oc) - set(nc))
        chg = []
        for ref in sorted(set(oc) & set(nc)):
            a, b = oc[ref], nc[ref]
            diffs = [k for k in ("partId", "value") if a[k] != b[k]]
            if diffs:
                chg.append((ref, a, b, diffs))
        print(f"=== {page}: comps {len(oc)}->{len(nc)} lines {ol}->{nl}  +{len(add)} -{len(rem)} ~{len(chg)}")
        total += len(add) + len(rem) + len(chg)
        for r in add:
            print(f"  + {r:6s} {nc[r]['partId']} value={nc[r]['value']!r}")
        for r in rem:
            print(f"  - {r:6s} {oc[r]['partId']} value={oc[r]['value']!r}")
        for ref, a, b, diffs in chg:
            for k in diffs:
                print(f"  ~ {ref:6s} {k}: {a[k]!r} -> {b[k]!r}")
    print("TOTAL changes:", total)


if __name__ == "__main__":
    main()
