// P1 value fixes per datasheets (BQ25792 + BQ77915): replace parts at same anchors, restub nets.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const REPL = [
  { ref: 'L1',  lcsc: 'C7497118', nets: { '1': 'SW1_C', '2': 'SW2_C' } },
  { ref: 'R55', lcsc: 'C844929', nets: { '1': 'REGN_C', '2': 'ILIM_C' } },
  { ref: 'R56', lcsc: 'C25803',  nets: { '1': 'ILIM_C', '2': 'GND' } },
  { ref: 'C55', lcsc: 'C1779',   nets: { '1': 'REGN_C', '2': 'GND' } },
  { ref: 'R46', lcsc: 'C25804',  nets: { '1': 'TS_BMS', '2': 'VTB_C' } },
  { ref: 'R43', lcsc: 'C601097', nets: { '1': 'SENSE', '2': 'BAT_B-' } },
  { ref: 'R40', lcsc: 'C844840', nets: { '1': 'VC1_N', '2': 'B1_CELL' } },
  { ref: 'R41', lcsc: 'C844840', nets: { '1': 'VC2_N', '2': 'B2_CELL' } },
  { ref: 'R42', lcsc: 'C844840', nets: { '1': 'VC3_N', '2': 'BAT_B+' } },
  { ref: 'C7',  lcsc: 'C15849',  nets: { '1': 'BAT_B-', '2': 'VC1_N' } },
  { ref: 'C8',  lcsc: 'C15849',  nets: { '1': 'VC1_N', '2': 'VC2_N' } },
  { ref: 'C48', lcsc: 'C15849',  nets: { '1': 'VC2_N', '2': 'VC3_N' } },
  { ref: 'RT2', lcsc: 'C52205399', nets: { '1': 'GND', '2': 'TS_CHG' } },
];
const out = { found: {}, repl: [], stubs: [] };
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
for (const r of REPL) {
  const oldId = byRef[r.ref];
  if (!oldId) { out.found[r.ref] = 'missing'; continue; }
  const d = await detail(oldId);
  if (!d) { out.found[r.ref] = 'no detail'; continue; }
  const x = d.x, y = d.y;
  for (const p of (d.pins || [])) {
    try { await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: oldId, pinId: p.pinId }); } catch (e) {}
  }
  try { const del = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: oldId }); if (!del.ok) { out.repl.push({ ref: r.ref, err: del.error }); continue; } } catch (e) { out.repl.push({ ref: r.ref, err: e.code }); continue; }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 12000 }).catch(() => false);
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(r.lcsc); } catch (e) {}
  if (!dev) { out.repl.push({ ref: r.ref, err: 'device ' + r.lcsc }); continue; }
  let newId = null;
  try {
    const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: dev.libraryUuid, name: dev.name, x, y, designator: r.ref, rotation: d.rotation || 0, mirror: !!d.mirror });
    if (a.ok) newId = a.value.primitiveId;
  } catch (e) {}
  out.repl.push({ ref: r.ref, id: newId, err: newId ? null : 'add failed' });
  if (!newId) continue;
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: newId });
  if (!g.ok) continue;
  for (const p of g.value) {
    const net = (r.nets || {})[p.pinNumber];
    if (!net) continue;
    const dx = (p.x >= x) ? 15 : -15;
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref: r.ref, pin: p.pinNumber, net, ok: w.ok ? 1 : w.error }); } catch (e) { out.stubs.push({ ref: r.ref, pin: p.pinNumber, err: e.code }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
