const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p2 = await ctxOf('P2_Power');
const r2 = await eda.sch_Document.getElementsInRegion({ ...p2, region: { minX: 0, minY: 0, maxX: 800, maxY: 700 }, types: ['Component'] });
for (const e of (r2.value || [])) {
  if (!['F1', 'D1'].includes(e.designator)) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...p2, primitiveId: e.primitiveId });
  out[e.designator] = d.ok ? { id: e.primitiveId, pins: d.value.pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) } : d.error;
}
const p6 = await ctxOf('P6_Antenna');
const r6 = await eda.sch_Document.getElementsInRegion({ ...p6, region: { minX: 0, minY: 0, maxX: 900, maxY: 700 }, types: ['Component'] });
for (const e of (r6.value || [])) {
  if (e.designator !== 'J7') continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...p6, primitiveId: e.primitiveId });
  out.J7 = d.ok ? { id: e.primitiveId, pins: d.value.pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) } : d.error;
}
return out;
