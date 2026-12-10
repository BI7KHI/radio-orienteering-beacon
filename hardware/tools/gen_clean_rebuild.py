#!/usr/bin/env python3
"""Emit a clean-rebuild script for one page.

Sequence in the emitted JS:
  1. clear No-Connect on every pin of every component (else wires cannot be removed)
  2. delete every existing wire group on the page
  3. lay one named stub per netlist pin
  4. restore No-Connect on the pins listed in the netlist's "nc" section
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PINS = os.path.join(ROOT, "hardware", "docs", "_work", "_pins.json")
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
OUTDIR = os.path.join(ROOT, "lceda-harness", "probes")

POWER_FLAGS = {
    "GND": "Ground",
    "+3V3": "Power", "+12V": "Power", "+5V": "Power",
    "+PA35V": "Power", "+PA144": "Power",
}

DELTA = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1)}


def main(netlist_path):
    spec = json.load(open(netlist_path, encoding="utf-8-sig"))
    page = spec["page"]
    pins = json.load(open(PINS, encoding="utf-8-sig"))

    comps, geo, side = [], {}, {}
    comp_pairs = []
    for c in pins:
        if c.get("page") != page or not c.get("ref"):
            continue
        comps.append(c["id"])
        comp_pairs.append({"id": c["id"], "ref": c["ref"]})
        seen = {}
        for p in c.get("pins") or []:
            name = p["n"]
            seen[name] = seen.get(name, 0) + 1
            key = name if seen[name] == 1 else "%s#%d" % (name, seen[name])
            geo[(c["ref"], key)] = (p["x"], p["y"])
            side[(c["ref"], key)] = p.get("side", "left")

    stubs, flags, missing = [], [], []
    for net, members in spec["nets"].items():
        for ref, pin in members:
            if (ref, pin) not in geo:
                missing.append("%s.%s" % (ref, pin))
                continue
            x, y = geo[(ref, pin)]
            dx, dy = DELTA.get(side[(ref, pin)], (-1, 0))
            ex, ey = x + dx * 20, y + dy * 20
            stubs.append({"net": net, "line": [[x, y], [ex, ey]]})

    nc = []
    for ref, pin in (spec.get("nc") or []):
        if (ref, pin) in geo:
            nc.append({"ref": ref, "pin": pin})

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

    js = """const COMPS = %s;
const DELETE = %s;
const STUBS = %s;
const FLAGS = %s;
const NCPINS = %s;
const COMPPAIRS = %s;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const PAGE = %s;
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { cleared: 0, removed: 0, added: 0, nc: 0, log: [] };
const cache = {};
for (const cid of COMPS) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: cid });
  if (!g.ok) continue;
  cache[cid] = g.value;
  for (const p of g.value) {
    const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: cid, pinId: p.pinId, noConnect: false });
    if (r.ok) out.cleared++;
  }
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 800, r));
for (const gid of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: gid });
  if (r.ok) out.removed++; else out.log.push(gid + ':' + r.error.code);
}
for (const f of FLAGS) {
  const rr = await eda.sch_SourcePrimitiveComponent.addNetFlag({ ...ctx, type: f.type, net: f.net, x: f.x, y: f.y, rotation: 0 });
  if (rr.ok) out.added++; else out.log.push('flag:' + f.net + ':' + rr.error.code);
}
for (const s of STUBS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net });
  if (r.ok) out.added++; else out.log.push('add:' + r.error.code);
}
for (const n of NCPINS) {
  const comp = COMPPAIRS.find(c => c.ref === n.ref);
  if (!comp || !cache[comp.id]) continue;
  const pinName = n.pin.indexOf('#') > 0 ? n.pin.split('#')[0] : n.pin;
  const match = cache[comp.id].filter(p => p.pinName === pinName);
  const idx = n.pin.indexOf('#') > 0 ? parseInt(n.pin.split('#')[1], 10) - 1 : 0;
  const p = match[idx];
  if (!p) continue;
  const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: comp.id, pinId: p.pinId, noConnect: true });
  if (r.ok) out.nc++;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
""" % (json.dumps(comps), json.dumps(sorted(groups)), json.dumps(stubs),
       json.dumps(flags), json.dumps(nc), json.dumps(comp_pairs), json.dumps(page))
    out = os.path.join(OUTDIR, "clean_%s.js" % page)
    open(out, "w", encoding="utf-8").write(js)
    print("%s: %d comps, %d stubs, %d old groups, %d nc -> %s"
          % (page, len(comps), len(stubs), len(groups), len(nc), out))
    if missing:
        print("  MISSING:", ", ".join(missing))


if __name__ == "__main__":
    main(sys.argv[1])
