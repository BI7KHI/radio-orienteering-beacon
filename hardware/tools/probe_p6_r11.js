const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P6_PA_144');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = { pins: {}, regions: {} };
for (const [ref, id] of [['R63', 'eae18ab47fc76859'], ['R11', 'ba3461d0ce58d44d'], ['Q7', '7bf4b959fc5e44ce'], ['R12', 'e388beb088ec47f6']]) {
  try { const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id }); out.pins[ref] = g.ok ? g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y })) : g.error; } catch (e) { out.pins[ref] = String(e); }
}
for (const [k, region] of Object.entries({ r11: { minX: 200, minY: 235, maxX: 420, maxY: 380 }, tx: { minX: 520, minY: 160, maxX: 640, maxY: 200 } })) {
  const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region, types: ['Wire', 'NetLabel'] });
  out.regions[k] = (r.value || []).map(e => ({ t: e.type, net: e.net, line: e.line, x: e.x, y: e.y, id: e.primitiveId }));
}
return out;
