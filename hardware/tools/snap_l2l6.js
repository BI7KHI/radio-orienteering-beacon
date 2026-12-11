const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = [];
const FIX = [['1a60aa470a62a108', 180, 525], ['59a27768f597a8ed', 440, 300]];
for (const [id, x, y] of FIX) {
  try {
    const r = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: id, x, y });
    out.push({ id, ok: r.ok ? r.value : r.error });
  } catch (e) { out.push({ id, err: e.code || String(e) }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
