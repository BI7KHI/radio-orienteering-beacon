const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = {};
for (const [ref, id] of [['L2', '1a60aa470a62a108'], ['L6', '59a27768f597a8ed']]) {
  try {
    const g = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    out[ref] = g.ok ? g.value : g.error;
  } catch (e) { out[ref] = 'ERR ' + (e.code || String(e)); }
}
return out;
