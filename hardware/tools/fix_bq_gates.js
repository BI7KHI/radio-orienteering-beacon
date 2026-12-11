// BQ77915 gate networks: RCHG 1k, RDSG 4.7k, RGS_DSG 1M, RGS_CHG 3.3M, CTRC/CTRD 10M
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const U10 = '18439730cf71d3c8', Q9 = 'f630b9eb17512da8', Q10 = '2a884b9441359afb';
const out = { removed: [], added: [], stubs: [] };
async function detail(id) {
  for (let i = 0; i < 3; i++) {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    if (d.ok && d.value && d.value.pins) return d.value;
    await new Promise(r => eda.sys_Timer.setTimeoutTimer('w' + i, 700, r));
  }
  return null;
}
const dU10 = await detail(U10), dQ9 = await detail(Q9), dQ10 = await detail(Q10);
if (!dU10 || !dQ9 || !dQ10) return { err: 'detail failed' };
const pin = (d, num) => (d.pins || []).find(x => x.pinNumber === num);

// 1) disconnect DSG/CHG/CTRC/CTRD pins
for (const [d, nums] of [[dU10, ['12', '13', '23', '24']], [dQ9, ['1']], [dQ10, ['1']]]) {
  for (const num of nums) {
    const p = pin(d, num);
    if (!p) { out.removed.push({ num, err: 'no pin' }); continue; }
    try { const r = await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: d.primitiveId, pinId: p.pinId }); out.removed.push({ num, removed: r.ok ? r.value.removedWires : r.error }); }
    catch (e) { out.removed.push({ num, err: e.code }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 25000 }).catch(() => false);

// 2) add gate resistors
const ADDS = [
  { ref: 'R71', lcsc: 'C21190', x: 300, y: 560 },
  { ref: 'R72', lcsc: 'C23162', x: 360, y: 560 },
  { ref: 'R73', lcsc: 'C269705', x: 300, y: 500 },
  { ref: 'R74', lcsc: 'C269525', x: 360, y: 500 },
  { ref: 'R75', lcsc: 'C325593', x: 300, y: 440 },
  { ref: 'R76', lcsc: 'C325593', x: 360, y: 440 },
];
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
const NETS = {
  R71: { '1': 'CHG_DRV', '2': 'CHG_G' },
  R72: { '1': 'DSG_DRV', '2': 'DSG_G' },
  R73: { '1': 'DSG_G', '2': 'SENSE' },
  R74: { '1': 'CHG_G', '2': 'GND' },
  R75: { '1': 'CTRC_C', '2': 'GND' },
  R76: { '1': 'CTRD_C', '2': 'GND' },
};
for (const a of ADDS) {
  const id = ids[a.ref]; if (!id) continue;
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  if (!g.ok) continue;
  for (const p of g.value) {
    const net = (NETS[a.ref] || {})[p.pinNumber]; if (!net) continue;
    const dx = (p.x >= a.x) ? 15 : -15;
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref: a.ref, pin: p.pinNumber, net, ok: w.ok ? 1 : w.error }); } catch (e) {}
  }
}
// 3) U10 / Q9 / Q10 stubs
const STUBS = [
  [dU10, '12', 'DSG_DRV'], [dU10, '13', 'CHG_DRV'], [dU10, '23', 'CTRC_C'], [dU10, '24', 'CTRD_C'],
  [dQ9, '1', 'DSG_G'], [dQ10, '1', 'CHG_G'],
];
for (const [d, num, net] of STUBS) {
  const p = pin(d, num);
  if (!p) { out.stubs.push({ num, err: 'no pin' }); continue; }
  const dx = (p.x >= d.x) ? 15 : -15;
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ id: d.primitiveId, num, net, ok: w.ok ? 1 : w.error }); } catch (e) { out.stubs.push({ id: d.primitiveId, num, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
