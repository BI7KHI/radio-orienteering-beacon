// remove duplicate stacked power flags on P2_Power (same pin coordinate 850,680)
const FLAGS = {"P2_Power": ["810d3af0492e8b76", "9b5d173619917c48"]};
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
for (const [page, ids] of Object.entries(FLAGS)) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  let n = 0, fail = 0;
  for (const id of ids) {
    const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: id });
    if (r.ok) n++; else fail++;
  }
  out[page] = { removed: n, failed: fail };
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
