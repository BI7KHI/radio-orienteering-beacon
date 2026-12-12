const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P3_MCU' };
const all = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -1000, minY: -1000, maxX: 3000, maxY: 3000 }, types: ['Component'] });
const out = [];
for (const e of (all.value || [])) {
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
  if (d.ok) out.push({ ref: e.designator, x: d.value.x, y: d.value.y });
}
return out.sort((a, b2) => a.x - b2.x || a.y - b2.y);
