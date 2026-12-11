const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = {};
for (const [ref, id] of [['L2', '1a60aa470a62a108'], ['L6', '59a27768f597a8ed']]) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  out[ref] = g.ok ? g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y })) : g.error;
}
return out;
