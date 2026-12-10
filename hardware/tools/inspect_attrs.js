// inspect attributes of a few ATTRMATCHCODE-flagged components
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const jobs = [["P1_Power", "d259a7c37ec97efb", "C2"], ["P1_Power", "9075c68695c82acf", "C6"], ["P4_PA_3V5", "a796e981ab48e901", "U5"], ["P5_PA_144", "55486d0dcd7e64c0", "J6"]];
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
