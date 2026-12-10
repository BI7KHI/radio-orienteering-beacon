// List Text elements (page notes) on every page
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = [];
for (const p of (b.schematic.page || [])) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: p.name };
  const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -100, minY: -100, maxX: 3000, maxY: 3000 }, types: ['Text'] });
  if (r.ok && (r.value || []).length) out.push({ page: p.name, texts: r.value.map(e => ({ id: e.primitiveId, text: e.text, x: e.x, y: e.y })) });
}
return out;
