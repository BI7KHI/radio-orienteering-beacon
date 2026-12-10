#!/usr/bin/env python3
"""Build one page's wiring from an explicit netlist file.

Netlist JSON: {"page": "P1_Power", "nets": {"NET": [["REF","PIN"], ...]}}

PIN is the pin *name* as returned by sch_SourcePin.getGeometry; when a symbol has
two pins with the same name use "NAME#2" for the second occurrence.

Every net becomes ONE polyline that visits its pins in order (L-shaped legs), so
each pin is a segment endpoint and the whole net is one wire group.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PINS = os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json")
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
OUTDIR = os.path.join(ROOT, "lceda-harness", "probes")


def main(netlist_path):
    spec = json.load(open(netlist_path, encoding="utf-8-sig"))
    page = spec["page"]
    pins = json.load(open(PINS, encoding="utf-8-sig"))

    coords = {}
    for c in pins:
        if c.get("page") != page or not c.get("ref"):
            continue
        seen = {}
        for p in c.get("pins") or []:
            name = p["n"]
            seen[name] = seen.get(name, 0) + 1
            key = name if seen[name] == 1 else "%s#%d" % (name, seen[name])
            coords[(c["ref"], key)] = (p["x"], p["y"])

    lines, missing = [], []
    for net, members in spec["nets"].items():
        pts = []
        for ref, pin in members:
            if (ref, pin) not in coords:
                missing.append("%s.%s" % (ref, pin))
                continue
            pts.append(coords[(ref, pin)])
        if len(pts) < 2:
            continue
        uniq = []
        for pt in pts:
            if not uniq or uniq[-1] != pt:
                uniq.append(pt)
        path = [list(uniq[0])]
        for (x, y) in uniq[1:]:
            cx, cy = path[-1]
            if cx != x and cy != y:
                path.append([x, cy])
            path.append([x, y])
        dedup = [path[0]]
        for pt in path[1:]:
            if pt != dedup[-1]:
                dedup.append(pt)
        lines.append({"name": net if not net.startswith("N_") else None, "line": dedup})

    groups = set()
    for ln in open(os.path.join(SCH, page + ".esch2"), encoding="utf-8-sig"):
        if '"type":"LINE"' not in ln:
            continue
        try:
            head, _, body = ln.strip().partition("||")
            d = json.loads(body.rstrip("|"))
        except Exception:
            continue
        if d.get("lineGroup"):
            groups.add(d["lineGroup"])

    js = """const DELETE = %s;
const LINES = %s;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: %s };
const out = { removed: 0, added: 0, log: [] };
for (const g of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: g });
  if (r.ok) out.removed++; else out.log.push('rm:' + r.error.code);
}
for (const l of LINES) {
  const opt = { ...ctx, line: l.line };
  if (l.name) opt.net = l.name;
  const r = await eda.sch_SourcePrimitiveWire.add(opt);
  if (r.ok) out.added++; else out.log.push('add:' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
""" % (json.dumps(sorted(groups)), json.dumps(lines), json.dumps(page))
    out = os.path.join(OUTDIR, "explicit_%s.js" % page)
    open(out, "w", encoding="utf-8").write(js)
    print("%s: %d nets, %d old groups -> %s" % (page, len(lines), len(groups), out))
    if missing:
        print("  MISSING PINS:", ", ".join(missing))


if __name__ == "__main__":
    main(sys.argv[1])
