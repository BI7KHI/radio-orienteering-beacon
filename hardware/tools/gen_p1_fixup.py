#!/usr/bin/env python3
"""P1 fix-up: J10 CC1/CC2 stubs + replace R58(100R)/C57(47nF)/C58(47nF) with correct parts."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
st = json.loads(open(os.path.join(ROOT, "hardware", "docs", "_work", "_p1_state.json"), encoding="utf-8-sig").read())
state = st.get("value") or st
p1 = json.loads(open(os.path.join(ROOT, "hardware", "docs", "_work", "_p1_all.json"), encoding="utf-8-sig").read())["value"]

comp = {c["ref"]: c for c in state["comps"]}
j10 = next(c for c in p1["comps"] if c["ref"] == "J10")
j10pins = {p["num"]: (round(p["x"], 2), round(p["y"], 2)) for p in j10["pins"]}

REPL = [
    {"ref": "R58", "lcsc": "C22775", "x": 820, "y": 520},   # 100R
    {"ref": "C57", "lcsc": "C1622", "x": 1040, "y": 680},   # 47nF BTST2
    {"ref": "C58", "lcsc": "C1622", "x": 1100, "y": 680},   # 47nF BTST1
]
NETS = {
    "R58": {"1": "BATP_C", "2": "BAT_B+"},
    "C57": {"1": "BTST2_C", "2": "SW2_C"},
    "C58": {"1": "BTST1_C", "2": "SW1_C"},
}

js = """
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 900, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const REPL = __REPL__;
const NETS = __NETS__;
const J10 = __J10__;
const out = { repl: [], stubs: [] };
// 1) replace the three wrong-value parts (delete + re-add at same anchor, then stub)
for (const r of REPL) {
  try { await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: r.oldId }); } catch (e) {}
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 12000 }).catch(() => false);
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(r.lcsc); } catch (e) {}
  if (!dev) { out.repl.push({ ref: r.ref, err: 'device' }); continue; }
  let id = null;
  try { const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: dev.libraryUuid, name: dev.name, x: r.x, y: r.y, designator: r.ref, rotation: 0, mirror: false }); id = a.ok ? a.value.primitiveId : null; out.repl.push({ ref: r.ref, id, err: a.ok ? null : a.error }); }
  catch (e) { out.repl.push({ ref: r.ref, err: e.code }); continue; }
  if (!id) continue;
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  if (!g.ok) continue;
  for (const p of g.value) {
    const net = (NETS[r.ref] || {})[p.pinNumber];
    if (!net) continue;
    const dx = (p.x === r.x) ? 15 : (p.x > r.x ? 15 : -15);
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref: r.ref, pin: p.pinNumber, net, ok: w.ok ? 1 : w.error }); } catch (e) { out.stubs.push({ ref: r.ref, pin: p.pinNumber, err: e.code }); }
  }
}
// 2) J10 CC1/CC2 stubs
for (const [pin, net] of [['A5', 'USB_CC1'], ['B5', 'USB_CC2']]) {
  const xy = J10[pin];
  if (!xy) { out.stubs.push({ pin, err: 'no coord' }); continue; }
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[xy[0], xy[1]], [xy[0] + 15, xy[1]]], net }); out.stubs.push({ pin, net, ok: w.ok ? 1 : w.error }); } catch (e) { out.stubs.push({ pin, net, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
"""
repl = []
for r in REPL:
    r2 = dict(r)
    r2["oldId"] = comp[r["ref"]]["id"]
    repl.append(r2)
js = (js.replace("__REPL__", json.dumps(repl, ensure_ascii=False))
        .replace("__NETS__", json.dumps(NETS))
        .replace("__J10__", json.dumps({"A5": j10pins.get("A5"), "B5": j10pins.get("B5")})))
open(os.path.join(ROOT, "hardware", "tools", "p1_fixup.js"), "w", encoding="utf-8").write(js)
print("repl:", [(r["ref"], r["oldId"]) for r in repl], "J10:", j10pins.get("A5"), j10pins.get("B5"))
