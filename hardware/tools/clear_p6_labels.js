// Delete every net label on P6 so stale labels cannot land on the new wires
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P6_PA_144');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['NetLabel'] });
let n = 0;
for (const e of (r.value || [])) {
  try { const d = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: e.primitiveId }); if (d.ok) n++; } catch (err) {}
}
return { labels: (r.value || []).length, removed: n };
