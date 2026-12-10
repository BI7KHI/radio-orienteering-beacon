#!/usr/bin/env python3
"""Dump every component pin (name+number+geometry) to _pins_full.json and build
a per-page netlist spec for route_page.py."""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
EXE = r"C:\Program Files (x86)\lceda-pro\lceda-pro.exe"
SESSION = open(os.path.join(ROOT, "hardware", "docs", "_work", "_session.txt")).read().strip()


def items():
    out = []
    for name in sorted(os.listdir(SCH)):
        if not name.endswith(".esch2"):
            continue
        page = name[:-6]
        desig = {}
        for line in open(os.path.join(SCH, name), encoding="utf-8-sig"):
            line = line.strip()
            if not line.startswith("{"):
                continue
            head, _, body = line.partition("||")
            try:
                t = json.loads(head)
                d = json.loads(body.rstrip("|"))
            except Exception:
                continue
            if t.get("type") == "ATTR" and d.get("key") == "Designator" and d.get("value"):
                desig[d.get("parentId")] = d["value"]
        for line in open(os.path.join(SCH, name), encoding="utf-8-sig"):
            line = line.strip()
            if '"type":"COMPONENT"' not in line:
                continue
            head, _, body = line.partition("||")
            try:
                t = json.loads(head)
            except Exception:
                continue
            out.append({"page": page, "id": t["id"], "ref": desig.get(t["id"])})
    return out


def main():
    it = [x for x in items() if x.get("ref")]
    tpl = open(os.path.join(ROOT, "hardware", "tools", "dump_pins_full_tpl.js"), encoding="utf-8").read()
    js = tpl.replace("%ITEMS%", json.dumps(it, ensure_ascii=False))
    jspath = os.path.join(ROOT, "hardware", "tools", "dump_pins_full.js")
    open(jspath, "w", encoding="utf-8").write(js)
    subprocess.run([EXE, "invoke", "--session", SESSION, "--code-file", jspath, "--ext-uuid", "eda"],
                   capture_output=True, text=True)
    out = subprocess.run([EXE, "invoke", "--session", SESSION, "--code-file", jspath, "--ext-uuid", "eda"],
                         capture_output=True, text=True)
    raw = json.loads(out.stdout)
    data = raw["value"]
    json.dump(data, open(os.path.join(ROOT, "hardware", "docs", "_work", "_pins_full.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("components", len(data))

    # build per-page spec from a netlist snapshot: pin number -> pin name
    snap_path = os.path.join(ROOT, "hardware", "docs", "_work", "_nets_round4.json")
    snap = json.loads(open(snap_path, encoding="utf-8-sig").read())["value"]
    num2name = {}
    for c in data:
        for p in c["pins"]:
            num2name[(c["ref"], str(p["num"]))] = p["n"]
    pages = {}
    for row in snap:
        net = row["name"]
        if net in ("(none)",):
            continue
        for pin in row["pins"]:
            ref, _, num = pin.partition(".")
            if ref not in pages.setdefault("__all__", {}):
                pass
            nm = num2name.get((ref, num))
            if not nm:
                continue
            cl = next((c for c in data if c["ref"] == ref), None)
            if not cl:
                continue
            pages.setdefault(cl["page"], {}).setdefault(net, []).append([ref, nm])
    for page, nets in pages.items():
        if page == "__all__":
            continue
        spec = {"page": page, "nets": nets}
        p = os.path.join(ROOT, "hardware", "docs", "netlist-%s.json" % page)
        json.dump(spec, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(page, "nets", len(nets))


if __name__ == "__main__":
    main()
