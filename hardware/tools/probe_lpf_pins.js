const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = {};
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 400, minY: 250, maxX: 680, maxY: 330 }, types: ['Component'] });
for (const e of (rr.value || [])) {
  if (!['L6', 'L12', 'L3', 'L7'].includes(e.designator)) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
  out[e.designator] = d.ok ? { pins: d.value.pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) } : d.error;
}
return out;
