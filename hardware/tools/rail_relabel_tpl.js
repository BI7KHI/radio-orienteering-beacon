// rail label reduction test: only the middle segment of each battery rail keeps the net name
const DELETE = %DELETE%;
const ADDS = %ADDS%;
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, fail: [] };
for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + r.error.code);
}
for (const a of ADDS) {
  const opt = { ...ctx, line: a.line };
  if (a.net) opt.net = a.net;
  const r = await eda.sch_SourcePrimitiveWire.add(opt);
  if (r.ok) out.added++; else out.fail.push('add:' + (a.net || 'unnamed') + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
