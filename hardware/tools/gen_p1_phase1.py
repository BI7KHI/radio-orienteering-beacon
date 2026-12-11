#!/usr/bin/env python3
"""Generate the P1 charger rework phase-1 script:
  * delete wires ending on the removed IP2368 block pins
  * remove U11/L1/C50/R48/R49/R50/R51/R52
  * mark J10 D+/D- No-Connect (J10 becomes PD-only charging port)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P1 = json.loads(open(os.path.join(ROOT, "hardware", "docs", "_work", "_p1_all.json"), encoding="utf-8-sig").read())["value"]

REMOVE_REFS = ["U11", "L1", "C50", "R48", "R49", "R50", "R51", "R52"]
removed = [{"ref": c["ref"], "id": c["id"]} for c in P1["comps"] if c["ref"] in REMOVE_REFS]
pinpts = []
for c in P1["comps"]:
    if c["ref"] in REMOVE_REFS:
        for p in c["pins"]:
            pinpts.append([round(p["x"], 2), round(p["y"], 2)])

JS = """
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const REM = __REM__;
const PTS = __PTS__;
const J10ID = '__J10ID__';
const out = { removed: [], delWires: 0, nc: [] };

const onRemoved = (x, y) => PTS.some(p => Math.abs(p[0] - x) < 0.02 && Math.abs(p[1] - y) < 0.02);
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Wire'] });
for (const e of (rr.value || [])) {
  const hit = (e.line || []).some(pt => onRemoved(pt[0], pt[1]));
  if (hit) {
    try { const d = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: e.primitiveId }); if (d.ok) out.delWires++; } catch (err) {}
  }
}
for (const c of REM) {
  try { const d = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: c.id }); out.removed.push({ ref: c.ref, ok: d.ok ? 1 : d.error }); }
  catch (e) { out.removed.push({ ref: c.ref, err: e.code }); }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 15000 }).catch(() => false);
}
// J10 D+/D- -> NC (get real pinIds first)
const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: J10ID });
if (g.ok) {
  for (const p of g.value) {
    if (p.pinNumber === 'A6' || p.pinNumber === 'A7' || p.pinName === 'A6' || p.pinName === 'A7') {
      try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: J10ID, pinId: p.pinId, noConnect: true }); out.nc.push({ pin: p.pinNumber, ok: r.ok ? 1 : r.error }); }
      catch (e) { out.nc.push({ pin: p.pinNumber, err: e.code || String(e) }); }
    }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
"""
j10 = next((c for c in P1["comps"] if c["ref"] == "J10"), None)
js = JS.replace("__REM__", json.dumps(removed, ensure_ascii=False)).replace("__PTS__", json.dumps(pinpts)).replace("__J10ID__", j10["id"] if j10 else "")
open(os.path.join(ROOT, "hardware", "tools", "p1_phase1_remove.js"), "w", encoding="utf-8").write(js)
print("removed:", [c["ref"] for c in removed], "pin points:", len(pinpts), "J10:", j10["id"] if j10 else None)
