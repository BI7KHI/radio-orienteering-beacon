// P1 net fixes (2b): add RT3 (BMS TS NTC), C74 (3rd PMID 10uF), R80/R81+C75/C76 (SRP/SRN filter)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const ADDS = [
  { ref: 'RT3', lcsc: 'C52205399', x: 270, y: 790, nets: { '1': 'GND', '2': 'TS_BMS' } },
  { ref: 'C74', lcsc: 'C15850',   x: 900, y: 490, nets: { '1': 'PMID_C', '2': 'GND' } },
  { ref: 'R80', lcsc: 'C22775',   x: 110, y: 380, nets: { '1': 'BAT_B-', '2': 'SRP_FILT' } },
  { ref: 'R81', lcsc: 'C22775',   x: 170, y: 380, nets: { '1': 'SENSE', '2': 'SRN_FILT' } },
  { ref: 'C75', lcsc: 'C14663',   x: 110, y: 340, nets: { '1': 'SRP_FILT', '2': 'BAT_B-' } },
  { ref: 'C76', lcsc: 'C14663',   x: 170, y: 340, nets: { '1': 'SRN_FILT', '2': 'BAT_B-' } },
];
const out = { added: [], stubs: [] };
const ids = {};
for (const a of ADDS) {
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(a.lcsc); } catch (e) {}
  if (!dev) { out.added.push({ ref: a.ref, err: 'device ' + a.lcsc }); continue; }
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
    const net = (a.nets || {})[p.pinNumber];
    if (!net) continue;
    const dx = (p.x >= a.x) ? 15 : -15;
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref: a.ref, pin: p.pinNumber, net, ok: w.ok ? 1 : w.error }); }
    catch (e) { out.stubs.push({ ref: a.ref, pin: p.pinNumber, err: e.code }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
