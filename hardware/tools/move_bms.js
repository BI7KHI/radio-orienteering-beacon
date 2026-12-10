// re-space the battery input area so net labels stop overlapping
const MOVES = [["5087dfa0ae131ae1", 180, 780, "C14663", "C40"], ["c8cbc7b6db172cec", 180, 720, "C14663", "C41"], ["1a40b120d39845c5", 180, 660, "C14663", "C42"], ["54efa70f7b106c4f", 180, 600, "C14663", "C43"], ["c29260d08e5e698e", 280, 780, "C4046643", "R40"], ["83f2bb0c89034a6c", 280, 720, "C4046643", "R41"], ["ab5c5a9923d91c83", 280, 660, "C4046643", "R42"], ["7036692a26c68314", 280, 580, "C700826", "RT2"]];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = [];
for (const [id, x, y, lcsc, ref] of MOVES) {
  const u = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: id, x, y });
  if (!u.ok) { out.push(ref + ':move:' + u.error.code); continue; }
  let d = null;
  try { const got = await eda.lib_Device.getByLcscIds(lcsc); d = Array.isArray(got) ? got[0] : got; } catch (e) {}
  if (!d) { out.push(ref + ':moved-no-rebind'); continue; }
  const r = await eda.sch_SourcePrimitiveComponent.replace({
    ...ctx, primitiveId: id, libraryUuid: d.symbol.libraryUuid, name: d.name
  });
  out.push(ref + ':' + (r.ok ? 'ok' : r.error.code));
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
