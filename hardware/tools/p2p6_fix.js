const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { labels: [], wire: null };
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p2 = await ctxOf('P2_Power');
out.wire = await eda.sch_SourcePrimitiveWire.remove({ ...p2, primitiveId: '334bce634936d35e' });
for (const [net, x, y, rot] of [['FUSED_12V', 165, 400, 0], ['FUSED_12V', 175, 390, 0]]) {
  const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p2, net, x, y, rotation: rot });
  out.labels.push(r.ok ? r.value : r.error);
}
const p6 = await ctxOf('P6_Antenna');
for (const [net, x, y, rot] of [['ANT_3V5', 315, 415, 0], ['ANT_3V5', 415, 415, 180]]) {
  const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p6, net, x, y, rotation: rot });
  out.labels.push(r.ok ? r.value : r.error);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
