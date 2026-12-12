// P5: merge J5 into J7 (single BNC). Remove J5, connect PA output to ANT_3V5,
// and add TPS54331 FB PWM injection (R77/C73/R78/D9/R79) driven by PWM_35 from MCU GPIO21.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1800, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const J5 = '7e7c16bac0a8526f', L4 = 'bf55cbf1fc41a5da', R64 = '19d19d8b75f874b6';
const out = { cut: [], del: null, removedWires: 0, added: [], stubs: [] };
async function detail(id) {
  for (let i = 0; i < 3; i++) {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    if (d.ok && d.value && d.value.pins) return d.value;
    await new Promise(r => eda.sys_Timer.setTimeoutTimer('r' + i, 600, r));
  }
  return null;
}
const dJ5 = await detail(J5);
if (!dJ5) return { err: 'J5 detail' };
for (const p of dJ5.pins) {
  try { const r = await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: J5, pinId: p.pinId }); out.cut.push({ pin: p.pinNumber, removed: r.ok ? r.value.removedWires : r.error }); } catch (e) { out.cut.push({ pin: p.pinNumber, err: e.code }); }
}
try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: J5 }); out.del = r.ok ? 1 : r.error; } catch (e) { out.del = e.code; }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
// delete remaining RF_OUT wires, then re-stub L4.2 / R64.1 as ANT_3V5
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Wire'] });
for (const e of (rr.value || [])) {
  if (e.net !== 'RF_OUT') continue;
  try { const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: e.primitiveId }); if (r.ok) out.removedWires++; } catch (err) {}
}
async function stubPin(id, num, net) {
  const d = await detail(id);
  const p = d && (d.pins || []).find(x => x.pinNumber === num);
  if (!p) return { num, err: 'no pin' };
  const dx = (p.x >= d.x) ? 15 : -15;
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); return { num, net, ok: w.ok ? 1 : w.error }; }
  catch (e) { return { num, net, err: e.code }; }
}
out.stubs.push(await stubPin(L4, '2', 'ANT_3V5'));
out.stubs.push(await stubPin(R64, '1', 'ANT_3V5'));
// add PWM injection parts
const ADDS = [
  { ref: 'R77', lcsc: 'C25804', x: 820, y: 400 },
  { ref: 'C73', lcsc: 'C15849', x: 880, y: 400 },
  { ref: 'R78', lcsc: 'C25803', x: 940, y: 400 },
  { ref: 'D9', lcsc: 'C126329', x: 820, y: 340 },
  { ref: 'R79', lcsc: 'C31850', x: 880, y: 340 },
];
const NETS = {
  R77: { '1': 'PWM_35', '2': 'RC_FILT' },
  C73: { '1': 'RC_FILT', '2': 'GND' },
  R78: { '1': 'RC_FILT', '2': 'GND' },
  R79: { '1': 'INJ_C', '2': 'FB_35' },
};
const ids = {};
for (const a of ADDS) {
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(a.lcsc); } catch (e) {}
  if (!dev) { out.added.push({ ref: a.ref, err: 'device' }); continue; }
  try {
    const r = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: dev.libraryUuid, name: dev.name, x: a.x, y: a.y, designator: a.ref, rotation: 0, mirror: false });
    if (r.ok) ids[a.ref] = r.value.primitiveId;
    out.added.push({ ref: a.ref, ok: r.ok ? 1 : r.error });
  } catch (e) { out.added.push({ ref: a.ref, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 25000 }).catch(() => false);
for (const a of ADDS) {
  const id = ids[a.ref]; if (!id) continue;
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  if (!g.ok) continue;
  for (const p of g.value) {
    let net = (NETS[a.ref] || {})[p.pinNumber];
    if (a.ref === 'D9') {
      const nm = (p.pinName || '').toUpperCase();
      if (nm.indexOf('A') >= 0 || nm.indexOf('ANODE') >= 0) net = 'RC_FILT';
      else if (nm.indexOf('K') >= 0 || nm.indexOf('CATH') >= 0) net = 'INJ_C';
      else net = (p.pinNumber === '1') ? 'INJ_C' : 'RC_FILT';
    }
    if (!net) continue;
    const dx = (p.x >= a.x) ? 15 : -15;
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref: a.ref, pin: p.pinNumber, name: p.pinName, net, ok: w.ok ? 1 : w.error }); } catch (e) { out.stubs.push({ ref: a.ref, pin: p.pinNumber, err: e.code }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
