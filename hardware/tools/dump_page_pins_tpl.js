// dump pins of one page: read component ids from the page's .esch2 is not possible here,
// so walk all components on the page via the project tree.
const PAGE = %PAGE%;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
if (!pg) return { err: 'no page' };
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const ids = %IDS%;
const out = [];
for (const [ref, id] of Object.entries(ids)) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  if (!g.ok) { out.push({ ref, err: g.error.code }); continue; }
  out.push({ ref, id, pins: g.value.map(p => ({ n: p.pinName, x: p.x, y: p.y })) });
}
return out;
