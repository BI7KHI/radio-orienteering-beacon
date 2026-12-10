// targeted note rewrite on P1_BMS (keeps the human-added frame + title block untouched)
const REMOVE = %REMOVE%;
const LINES = %LINES%;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = { removed: 0, added: 0, fail: [] };
for (const id of REMOVE) {
  const r = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push(id + ':' + r.error.code);
}
let y = 300;
for (const t of LINES) {
  const r = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: t, x: 90, y, rotation: 0 });
  if (r.ok) out.added++; else out.fail.push('add:' + r.error.code);
  y -= 22;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
