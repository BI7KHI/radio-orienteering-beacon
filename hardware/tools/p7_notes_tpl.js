// add the notes block to the BMS page
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P7_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 800, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P7_BMS' };
const lines = %LINES%;
let y = 300;
const made = [];
for (const t of lines) {
  const r = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: t, x: 90, y, rotation: 0 });
  if (r.ok) made.push(r.value.primitiveId);
  y -= 22;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return { added: made.length };
