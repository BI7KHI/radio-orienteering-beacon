const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P6_Antenna' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 0, minY: 0, maxX: 900, maxY: 700 }, types: ['Component'] });
const out = {};
for (const e of (rr.value || [])) {
  if (!['R64', 'R66', 'D7', 'R61', 'R62', 'U8', 'U9'].includes(e.designator)) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
  out[e.designator] = d.ok ? { id: e.primitiveId, x: d.value.x, y: d.value.y, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) } : d.error;
}
return out;
