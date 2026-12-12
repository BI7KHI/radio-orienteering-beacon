const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 1300, maxY: 900 }, types: ['Component'] });
const byRef = {};
for (const e of (rr.value || [])) byRef[e.designator] = e.primitiveId;
const STUBS = [
  ['J9', '1', 'BAT_B+'],
  ['J9', '2', 'B2_CELL'],
  ['J9', '3', 'B1_CELL'],
  ['Q9', '2', 'SENSE'],
];
const out = { pins: {}, stubs: [] };
const cache = {};
async function detail(id) {
  for (let i = 0; i < 3; i++) {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    if (d.ok && d.value && d.value.pins) return d.value;
    await new Promise(r => eda.sys_Timer.setTimeoutTimer('r' + i, 500, r));
  }
  return null;
}
for (const [ref, num, net] of STUBS) {
  const id = byRef[ref];
  if (!id) { out.stubs.push({ ref, num, err: 'missing comp' }); continue; }
  if (!cache[id]) cache[id] = await detail(id);
  const d = cache[id];
  const p = d && (d.pins || []).find(x => x.pinNumber === num);
  if (!p) { out.stubs.push({ ref, num, err: 'no pin' }); continue; }
  out.pins[ref + '.' + num] = { x: p.x, y: p.y };
  const dx = (p.x >= d.x) ? 15 : -15;
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref, num, net, ok: w.ok ? 1 : w.error }); }
  catch (e) { out.stubs.push({ ref, num, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
