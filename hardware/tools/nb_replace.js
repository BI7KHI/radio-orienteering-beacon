const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { replace: {} };
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p5 = await ctxOf('P5_PA_3V5');
for (const [ref, id, name] of [
  ['C13', '21d5ff0611798e5b', 'GRM1885C1H122JA01D'],
  ['C28', 'dbdefe337db6b6f2', 'GRM1885C1H122JA01D'],
  ['C26', '1bd06136af0f63a1', 'GRM1885C1H201JA01D']
]) {
  const r = await eda.sch_SourcePrimitiveComponent.replace({ ...p5, primitiveId: id, libraryUuid: LIB, name });
  out.replace[ref] = r.ok ? r.value : r.error;
}
const p2 = await ctxOf('P2_Power');
for (const [ref, id, name] of [
  ['L20', '3caaef15d768a331', 'TNR6045S-4R7MTF'],
  ['F1', '849761358f94f985', '1210L150/16WR_C207048']
]) {
  const r = await eda.sch_SourcePrimitiveComponent.replace({ ...p2, primitiveId: id, libraryUuid: LIB, name });
  out.replace[ref] = r.ok ? r.value : r.error;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
