#!/usr/bin/env python3
"""Re-stub P1 pins that lost BAT_B+ when the old IP2368 wire group was deleted."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p1 = json.loads(open(os.path.join(ROOT, "hardware", "docs", "_work", "_p1_all.json"), encoding="utf-8-sig").read())["value"]
want = [("C47", "1"), ("Q11", "2"), ("R46", "2"), ("R47", "1")]
pts = []
for ref, num in want:
    c = next((c for c in p1["comps"] if c["ref"] == ref), None)
    if not c:
        print("missing", ref)
        continue
    p = next((p for p in c["pins"] if p["num"] == num), None)
    if p:
        pts.append({"x": round(p["x"], 2), "y": round(p["y"], 2), "net": "BAT_B+"})

js = """
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 900, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const PTS = __PTS__;
const out = [];
for (const p of PTS) {
  try {
    const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + 15, p.y]], net: p.net });
    out.push({ x: p.x, y: p.y, net: p.net, ok: w.ok ? 1 : w.error });
  } catch (e) { out.push({ x: p.x, y: p.y, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
"""
open(os.path.join(ROOT, "hardware", "tools", "p1_restub_bat.js"), "w", encoding="utf-8").write(js.replace("__PTS__", json.dumps(pts)))
print(pts)
