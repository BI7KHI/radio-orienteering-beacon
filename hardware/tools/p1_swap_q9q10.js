// Replace Q9/Q10 (AO3400A, Vgs ±12V) with DMN3051L-7 (30V, Vgs ±20V, 5.8A, 38mΩ)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const LCSC = 'C155348';
const TARGETS = [
  { ref: 'Q9', nets: { G: 'DSG_G', S: 'SENSE', D: 'FET_MID' } },
  { ref: 'Q10', nets: { G: 'CHG_G', S: 'GND', D: 'FET_MID' } },
];
const out = { repl: [], stubs: [] };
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
let dev = null;
try { dev = await eda.lib_Device.getByLcscIds(LCSC); } catch (e) {}
if (!dev) return { err: 'device lookup ' + LCSC };
for (const t of TARGETS) {
  const oldId = byRef[t.ref];
  if (!oldId) { out.repl.push({ ref: t.ref, err: 'missing' }); continue; }
  const d = await detail(oldId);
  if (!d) { out.repl.push({ ref: t.ref, err: 'no detail' }); continue; }
  const { x, y, rotation, mirror } = d;
  for (const p of (d.pins || [])) {
    try { await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: oldId, pinId: p.pinId }); } catch (e) {}
  }
  try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: oldId }); if (!r.ok) { out.repl.push({ ref: t.ref, err: r.error }); continue; } } catch (e) { out.repl.push({ ref: t.ref, err: e.code }); continue; }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 15000 }).catch(() => false);
  let newId = null;
  try {
    const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: dev.libraryUuid, name: dev.name, x, y, designator: t.ref, rotation, mirror });
    if (a.ok) newId = a.value.primitiveId;
  } catch (e) {}
  out.repl.push({ ref: t.ref, id: newId, x, y, rotation, mirror });
  if (!newId) continue;
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: newId });
  if (!g.ok) continue;
  for (const p of g.value) {
    const nm = (p.pinName || '').toUpperCase();
    const net = t.nets[nm] || t.nets[nm[0]] || null;
    if (!net) { out.stubs.push({ ref: t.ref, pin: p.pinNumber, name: p.pinName, err: 'no net mapping' }); continue; }
    const dx = (p.x >= x) ? 15 : -15;
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref: t.ref, pin: p.pinNumber, name: p.pinName, net, ok: w.ok ? 1 : w.error }); }
    catch (e) { out.stubs.push({ ref: t.ref, pin: p.pinNumber, err: e.code }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
