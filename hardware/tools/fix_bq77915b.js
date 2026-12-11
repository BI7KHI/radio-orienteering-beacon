// BQ77915 support fixes part 2: disconnect wrong pins, then re-stub with correct nets.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const U10 = '18439730cf71d3c8', R46 = '55851a0d74079c4c', Q10 = '2a884b9441359afb';
const out = { removed: [], stubs: [], nc: [] };
async function detail(id) {
  for (let i = 0; i < 3; i++) {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    if (d.ok && d.value && d.value.pins) return d.value;
    await new Promise(r => eda.sys_Timer.setTimeoutTimer('w' + i, 800, r));
  }
  return null;
}
const dU10 = await detail(U10);
if (!dU10) return { err: 'U10 detail unavailable' };
const dR46 = await detail(R46);
const dQ10 = await detail(Q10);
const pinOf = (d, num) => (d && d.pins || []).find(x => x.pinNumber === num);

// 1) disconnect
const DISC = [[dU10, ['1', '2', '10', '11', '14', '15', '17', '19', '22']], [dR46, ['2']], [dQ10, ['2']]];
for (const [d, nums] of DISC) {
  if (!d) continue;
  for (const num of nums) {
    const p = pinOf(d, num);
    if (!p) { out.removed.push({ num, err: 'no pin' }); continue; }
    try { const r = await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: d.primitiveId, pinId: p.pinId }); out.removed.push({ num, removed: r.ok ? r.value.removedWires : r.error }); }
    catch (e) { out.removed.push({ num, err: e.code || String(e) }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 25000 }).catch(() => false);

// 2) re-stub
const STUBS = [
  [dU10, '1', 'VDD_C'], [dU10, '2', 'AVDD_C'], [dU10, '10', 'BAT_B-'], [dU10, '11', 'SENSE'],
  [dU10, '14', 'LD_C'], [dU10, '16', 'GND'], [dU10, '17', 'OCDP_C'], [dU10, '19', 'VTB_C'],
  [dU10, '20', 'GND'], [dU10, '22', 'PRES_C'], [dU10, '23', 'GND'], [dU10, '24', 'GND'],
  [dR46, '2', 'VTB_C'], [dQ10, '2', 'GND'],
];
for (const [d, num, net] of STUBS) {
  const p = pinOf(d, num);
  if (!p) { out.stubs.push({ num, err: 'no pin' }); continue; }
  const dx = (p.x >= d.x) ? 15 : -15;
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ num, net, ok: w.ok ? 1 : w.error }); }
  catch (e) { out.stubs.push({ num, net, err: e.code }); }
}
// 3) LPWR floating
const lw = pinOf(dU10, '15');
if (lw) { try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: U10, pinId: lw.pinId, noConnect: true }); out.nc.push({ pin: '15', ok: r.ok ? 1 : r.error }); } catch (e) { out.nc.push({ pin: '15', err: e.code }); } }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
