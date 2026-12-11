const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
for (const p of (b.schematic.page || [])) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: p.name };
  try {
    const r = await eda.sch_Document.checkComponentOverlaps({ ...ctx });
    out[p.name] = r.ok ? r.value : r.error;
  } catch (e) { out[p.name] = 'ERR ' + (e.code || String(e)); }
}
return out;
