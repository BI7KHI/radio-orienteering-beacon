// bulk rebind: refresh component attributes from their library device
const JOBS = %JOBS%;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { ok: 0, fail: 0, log: [] };
for (const [page, id, ref, lcsc] of JOBS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  let d = null;
  try {
    const got = await eda.lib_Device.getByLcscIds(lcsc);
    d = Array.isArray(got) ? got[0] : got;
  } catch (e) { /* ignore */ }
  if (!d) { out.fail++; out.log.push(ref + ':nodev:' + lcsc); continue; }
  const r = await eda.sch_SourcePrimitiveComponent.replace({
    ...ctx, primitiveId: id, libraryUuid: d.symbol.libraryUuid, name: d.name
  });
  if (r.ok) out.ok++; else { out.fail++; out.log.push(ref + ':' + r.error.code); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
