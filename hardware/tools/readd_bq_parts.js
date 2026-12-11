// Re-add BQ77915 support parts at well-separated positions + restub lost pins (R43.2, CBO).
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const ADDS = [
  { ref: 'R70', lcsc: 'C21190', x: 210, y: 720, nets: { '1': 'BAT_B+', '2': 'VDD_C' } },
  { ref: 'C72', lcsc: 'C15849', x: 210, y: 660, nets: { '1': 'VDD_C', '2': 'GND' } },
  { ref: 'C71', lcsc: 'C15849', x: 210, y: 600, nets: { '1': 'AVDD_C', '2': 'GND' } },
  { ref: 'R67', lcsc: 'C25804', x: 210, y: 540, nets: { '1': 'BAT_B+', '2': 'PRES_C' } },
  { ref: 'R68', lcsc: 'C114622', x: 210, y: 480, nets: { '1': 'LD_C', '2': 'GND' } },
  { ref: 'R69', lcsc: 'C25803', x: 210, y: 420, nets: { '1': 'OCDP_C', '2': 'GND' } },
];
const out = { added: [], stubs: [], extra: [], nc: [] };
for (const a of ADDS) {
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(a.lcsc); } catch (e) {}
  if (!dev) { out.added.push({ ref: a.ref, err: 'device' }); continue; }
  try {
    const r = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: dev.libraryUuid, name: dev.name, x: a.x, y: a.y, designator: a.ref, rotation: 0, mirror: false });
    out.added.push({ ref: a.ref, id: r.ok ? r.value.primitiveId : null, err: r.ok ? null : r.error });
  } catch (e) { out.added.push({ ref: a.ref, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
for (const a of ADDS) {
  const rec = out.added.find(x => x.ref === a.ref && x.id);
  if (!rec) continue;
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: rec.id });
  if (!g.ok) continue;
  for (const p of g.value) {
    const net = (a.nets || {})[p.pinNumber];
    if (!net) continue;
    const dx = (p.x >= a.x) ? 15 : -15;
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref: a.ref, pin: p.pinNumber, net, ok: w.ok ? 1 : w.error }); } catch (e) { out.stubs.push({ ref: a.ref, pin: p.pinNumber, err: e.code }); }
  }
}
// R43 pin 2 -> BAT_B-  (from P1 snapshot)
const R43 = '1024e3a865d3bc21';
const d43 = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: R43 });
if (d43.ok && d43.value && d43.value.pins) {
  const p = d43.value.pins.find(x => x.pinNumber === '2');
  if (p) {
    const dx = (p.x >= d43.value.x) ? 15 : -15;
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net: 'BAT_B-' }); out.extra.push({ pin: 'R43.2', ok: w.ok ? 1 : w.error }); } catch (e) { out.extra.push({ pin: 'R43.2', err: e.code }); }
  }
}
// U10 CBO (21) floating -> NC
const U10 = '18439730cf71d3c8';
const d10 = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: U10 });
if (d10.ok && d10.value && d10.value.pins) {
  const p = d10.value.pins.find(x => x.pinNumber === '21');
  if (p) { try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: U10, pinId: p.pinId, noConnect: true }); out.nc.push({ pin: '21', ok: r.ok ? 1 : r.error }); } catch (e) { out.nc.push({ pin: '21', err: e.code }); } }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
