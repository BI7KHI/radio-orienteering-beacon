// re-space the battery input area so net labels stop overlapping
const MOVES = %MOVES%;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P7_BMS' };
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
