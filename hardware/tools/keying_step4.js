const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p3 = await ctxOf('P3_MCU');
out.renameUser = await eda.sch_SourcePrimitiveAttribute.updateNetLabel({ ...p3, primitiveId: 'bc78dfe259224e54', net: 'KEY_PA_MCU' });
const p5 = await ctxOf('P5_PA_3V5');
out.gateWire = await eda.sch_SourcePrimitiveWire.add({ ...p5, line: [[445, 410], [435, 410], [435, 425]], net: 'GATE_KEY' });
out.gateLabel = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p5, net: 'GATE_KEY', x: 445, y: 410 });
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
return out;
