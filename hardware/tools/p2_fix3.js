const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P2_Power');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P2_Power' };
const out = [];
for (const [net, x, y] of [['FUSED_12V', 175, 445], ['+12V', 175, 485], ['GND', 195, 465]]) {
  const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x, y, rotation: 0 });
  out.push(r.ok ? r.value : r.error);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
