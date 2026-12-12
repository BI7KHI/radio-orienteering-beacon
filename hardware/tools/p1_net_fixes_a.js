// P1 net fixes (2a): split TS into TS_CHG/TS_BMS, remove R53 (BAT pins direct), start SRP/SRN filters
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = { cut: [], del: null, stubs: [] };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 1300, maxY: 900 }, types: ['Component'] });
const byRef = {};
for (const e of (rr.value || [])) byRef[e.designator] = e.primitiveId;
async function detail(id) {
  for (let i = 0; i < 3; i++) {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    if (d.ok && d.value && d.value.pins) return d.value;
    await new Promise(r => eda.sys_Timer.setTimeoutTimer('r' + i, 500, r));
  }
  return null;
}
// 1) cut pins
const CUT = [
  ['U11', ['16', '22', '23']],
  ['R57', ['2']],
  ['U10', ['18', '10', '11']],   // TS, SRP, SRN
  ['C45', ['1']], ['C49', ['2']], ['C66', ['1']], ['C67', ['1']],
  ['R53', ['1', '2']],
];
for (const [ref, nums] of CUT) {
  const id = byRef[ref];
  if (!id) { out.cut.push({ ref, err: 'missing' }); continue; }
  const d = await detail(id);
  if (!d) { out.cut.push({ ref, err: 'no detail' }); continue; }
  for (const num of nums) {
    const p = (d.pins || []).find(x => x.pinNumber === num);
    if (!p) { out.cut.push({ ref, num, err: 'no pin' }); continue; }
    try { const r = await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: id, pinId: p.pinId }); out.cut.push({ ref, num, removed: r.ok ? r.value.removedWires : r.error }); }
    catch (e) { out.cut.push({ ref, num, err: e.code }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 25000 }).catch(() => false);
// 2) delete R53
const r53id = byRef['R53'];
if (r53id) {
  try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: r53id }); out.del = r.ok ? 1 : r.error; } catch (e) { out.del = e.code; }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 15000 }).catch(() => false);
}
// 3) restub with new nets
const STUBS = [
  ['U11', '16', 'TS_CHG'], ['R57', '2', 'TS_CHG'], ['U10', '18', 'TS_BMS'],
  ['U11', '22', 'BAT_B+'], ['U11', '23', 'BAT_B+'],
  ['C45', '1', 'BAT_B+'], ['C49', '2', 'BAT_B+'], ['C66', '1', 'BAT_B+'], ['C67', '1', 'BAT_B+'],
  ['U10', '10', 'SRP_FILT'], ['U10', '11', 'SRN_FILT'],
];
const cache = {};
for (const [ref, num, net] of STUBS) {
  const id = byRef[ref];
  if (!id) { out.stubs.push({ ref, num, err: 'missing' }); continue; }
  if (!cache[id]) cache[id] = await detail(id);
  const d = cache[id];
  const p = d && (d.pins || []).find(x => x.pinNumber === num);
  if (!p) { out.stubs.push({ ref, num, err: 'no pin' }); continue; }
  const dx = (p.x >= d.x) ? 15 : -15;
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref, num, net, ok: w.ok ? 1 : w.error }); }
  catch (e) { out.stubs.push({ ref, num, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
