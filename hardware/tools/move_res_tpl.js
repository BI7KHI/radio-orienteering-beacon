// separate the sense resistors so their pins never land on the same coordinate
const MOVES = %MOVES%;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = [];
for (const [id, x, y, lcsc, ref] of MOVES) {
  const u = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: id, x, y });
  if (!u.ok) { out.push(ref + ':move:' + u.error.code); continue; }
  let d = null;
  try { const got = await eda.lib_Device.getByLcscIds(lcsc); d = Array.isArray(got) ? got[0] : got; } catch (e) {}
  if (d) {
    await eda.sch_SourcePrimitiveComponent.replace({
      ...ctx, primitiveId: id, libraryUuid: d.symbol.libraryUuid, name: d.name
    });
  }
  out.push(ref + ':ok');
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
