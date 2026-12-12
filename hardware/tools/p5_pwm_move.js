// Reposition P5 PWM parts inside the A4 frame (page is 826x582 units; x>800 was outside)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = { found: {}, delWires: 0, added: [], stubs: [] };
async function detail(id) {
  for (let i = 0; i < 3; i++) {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    if (d.ok && d.value && d.value.pins) return d.value;
    await new Promise(r => eda.sys_Timer.setTimeoutTimer('r' + i, 600, r));
  }
  return null;
}
// locate the five parts
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 1200, maxY: 1000 }, types: ['Component'] });
const byRef = {};
for (const e of (rr.value || [])) if (['R77', 'C73', 'R78', 'D9', 'R79'].includes(e.designator)) byRef[e.designator] = e.primitiveId;
// cut their pin wires, remove them
for (const [ref, id] of Object.entries(byRef)) {
  const d = await detail(id);
  if (d) for (const p of d.pins) { try { await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: id, pinId: p.pinId }); } catch (e) {} }
  try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: id }); out.found[ref] = r.ok ? 1 : r.error; } catch (e) { out.found[ref] = e.code; }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
// delete leftover stub wires in the old outside area
const wr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 795, minY: 300, maxX: 1050, maxY: 460 }, types: ['Wire'] });
for (const e of (wr.value || [])) {
  try { const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: e.primitiveId }); if (r.ok) out.delWires++; } catch (err) {}
}
// re-add inside the frame
const ADDS = [
  { ref: 'R77', lcsc: 'C25804', x: 700, y: 420, nets: { '1': 'PWM_35', '2': 'RC_FILT' } },
  { ref: 'C73', lcsc: 'C15849', x: 760, y: 420, nets: { '1': 'RC_FILT', '2': 'GND' } },
  { ref: 'R78', lcsc: 'C25803', x: 700, y: 360, nets: { '1': 'RC_FILT', '2': 'GND' } },
  { ref: 'D9', lcsc: 'C126329', x: 760, y: 360, diode: true },
  { ref: 'R79', lcsc: 'C31850', x: 700, y: 480, nets: { '1': 'INJ_C', '2': 'FB_35' } },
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
for (const a of ADDS) {
  const id = ids[a.ref]; if (!id) continue;
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  if (!g.ok) continue;
  for (const p of g.value) {
    let net = a.diode ? null : (a.nets || {})[p.pinNumber];
    if (a.diode) {
      const nm = (p.pinName || '').toUpperCase();
      if (nm.indexOf('A') >= 0) net = 'RC_FILT';
      else if (nm.indexOf('K') >= 0) net = 'INJ_C';
      else net = (p.pinNumber === '1') ? 'INJ_C' : 'RC_FILT';
    }
    if (!net) continue;
    const dx = (p.x >= a.x) ? 15 : -15;
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.stubs.push({ ref: a.ref, pin: p.pinNumber, net, ok: w.ok ? 1 : w.error }); } catch (e) { out.stubs.push({ ref: a.ref, pin: p.pinNumber, err: e.code }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
