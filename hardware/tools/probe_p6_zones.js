const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P6_PA_144');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = {};
for (const [k, region] of Object.entries({ tx: { minX: 500, minY: 150, maxX: 640, maxY: 220 }, u7: { minX: 10, minY: 260, maxX: 200, maxY: 400 } })) {
  const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region, types: ['Wire', 'NetLabel'] });
  out[k] = (r.value || []).map(e => ({ t: e.type, net: e.net, x: e.x, y: e.y, line: e.line, id: e.primitiveId }));
}
return out;
