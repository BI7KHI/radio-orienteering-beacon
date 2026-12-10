// separate the sense resistors so their pins never land on the same coordinate
const MOVES = [["c29260d08e5e698e", 280, 700, "C4046643", "R40"], ["83f2bb0c89034a6c", 340, 740, "C4046643", "R41"], ["ab5c5a9923d91c83", 400, 780, "C4046643", "R42"]];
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
