// Clean up the mis-placed BQ support parts (they overlapped): delete parts + their stub wires.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const PARTS = {
  R70: '5fa5331335981fb9', C72: 'adbc2f2af32ed198', C71: 'd0d0fff21437eb12',
  R67: '294665adc7c85d43', R68: 'fce9122a4e102813', R69: '140293b293b622c5',
};
const PTS = [];
const out = { pins: [], delWires: 0, removed: [] };
for (const [ref, id] of Object.entries(PARTS)) {
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
  if (d.ok && d.value && d.value.pins) {
    for (const p of d.value.pins) PTS.push([p.x, p.y]);
  }
  out.pins.push({ ref, n: (d.ok && d.value && d.value.pins) ? d.value.pins.length : 0 });
}
const onPt = (x, y) => PTS.some(p => Math.abs(p[0] - x) < 0.01 && Math.abs(p[1] - y) < 0.01);
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 240, minY: 680, maxX: 400, maxY: 760 }, types: ['Wire'] });
for (const e of (rr.value || [])) {
  const hit = (e.line || []).some(pt => onPt(pt[0], pt[1]));
  if (hit) {
    try { const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: e.primitiveId }); if (r.ok) out.delWires++; } catch (err) {}
  }
}
for (const [ref, id] of Object.entries(PARTS)) {
  try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: id }); out.removed.push({ ref, ok: r.ok ? 1 : r.error }); } catch (e) { out.removed.push({ ref, err: e.code }); }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 15000 }).catch(() => false);
}
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
