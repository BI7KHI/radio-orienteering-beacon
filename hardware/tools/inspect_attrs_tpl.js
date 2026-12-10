// inspect attributes of a few ATTRMATCHCODE-flagged components
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const jobs = %JOBS%;
const out = [];
for (const [page, id, ref] of jobs) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  const g = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
  if (!g.ok) { out.push({ ref, err: g.error.code }); continue; }
  const v = g.value;
  out.push({
    ref, page,
    partId: v.partId,
    attrs: (v.attributes || []).map(a => a.key + '=' + a.value + (a.valueVisible ? '' : '(hidden)'))
  });
}
return out;
