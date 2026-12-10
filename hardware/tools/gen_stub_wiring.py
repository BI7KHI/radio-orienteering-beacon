#!/usr/bin/env python3
"""Stub-per-pin wiring: the safe way to wire a dense page.

For every pin listed in the netlist, draw a short stub outward (in the pin's own
side direction) and give it the net name.  Stubs never cross other pins, so no
accidental connection can happen; connectivity comes from the shared net name.

Output: lceda-harness/probes/stub_<page>.js
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PINS = os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json")
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
OUTDIR = os.path.join(ROOT, "lceda-harness", "probes")

DELTA = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1)}
LEN = 20


def main(netlist_path):
    spec = json.load(open(netlist_path, encoding="utf-8-sig"))
    page = spec["page"]
    pins = json.load(open(PINS, encoding="utf-8-sig"))

    geo, side = {}, {}
    for c in pins:
        if c.get("page") != page or not c.get("ref"):
            continue
        seen = {}
        for p in c.get("pins") or []:
            name = p["n"]
            seen[name] = seen.get(name, 0) + 1
            key = name if seen[name] == 1 else "%s#%d" % (name, seen[name])
            geo[(c["ref"], key)] = (p["x"], p["y"])
            side[(c["ref"], key)] = p.get("side", "left")

    stubs, missing = [], []
    for net, members in spec["nets"].items():
        for ref, pin in members:
            key = (ref, pin)
            if key not in geo:
                missing.append("%s.%s" % key)
                continue
            x, y = geo[key]
            dx, dy = DELTA.get(side[key], (-1, 0))
            stubs.append({"net": net, "line": [[x, y], [x + dx * LEN, y + dy * LEN]]})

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
const STUBS = %s;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: %s };
const out = { removed: 0, added: 0, log: [] };
for (const g of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: g });
  if (r.ok) out.removed++; else out.log.push('rm:' + r.error.code);
}
for (const s of STUBS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net });
  if (r.ok) out.added++; else out.log.push('add:' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
""" % (json.dumps(sorted(groups)), json.dumps(stubs), json.dumps(page))
    out = os.path.join(OUTDIR, "stub_%s.js" % page)
    open(out, "w", encoding="utf-8").write(js)
    print("%s: %d stubs, %d old groups -> %s" % (page, len(stubs), len(groups), out))
    if missing:
        print("  MISSING:", ", ".join(missing))


if __name__ == "__main__":
    main(sys.argv[1])
