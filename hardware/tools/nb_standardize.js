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
for (const [id, name] of [['19d19d8b75f874b6', '0603WAF1003T5E'], ['b208d029570623f2', 'CC0603KRX7R9BB104'], ['96182dcf8c3ad516', 'CC0603KRX7R9BB104'], ['47dcfdf9df7871a2', '0603WAF1003T5E']]) {
  const r = await eda.sch_SourcePrimitiveComponent.replace({ ...p5, primitiveId: id, libraryUuid: LIB, name });
  out.replace[id] = r.ok ? r.value : r.error;
}
const p6 = await ctxOf('P6_Antenna');
for (const [id, name] of [['2a7815936510794d', '0603WAF1003T5E'], ['fd7554cb240c7f5e', 'SMBJ30A_C113998']]) {
  const r = await eda.sch_SourcePrimitiveComponent.replace({ ...p6, primitiveId: id, libraryUuid: LIB, name });
  out.replace[id] = r.ok ? r.value : r.error;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
return out;
