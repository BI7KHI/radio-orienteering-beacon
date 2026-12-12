const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = {};
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p5 = await ctxOf('P5_PA_3V5');
out.R64 = await eda.sch_SourcePrimitiveComponent.replace({ ...p5, primitiveId: '19d19d8b75f874b6', libraryUuid: LIB, name: '0603WAF1002T5E' });
const p6 = await ctxOf('P6_Antenna');
out.R66 = await eda.sch_SourcePrimitiveComponent.replace({ ...p6, primitiveId: '2a7815936510794d', libraryUuid: LIB, name: '0603WAF1002T5E' });
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
