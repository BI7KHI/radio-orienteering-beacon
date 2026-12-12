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
const p5 = await ctxOf('P5_PA_3V5');
// 1) Q2 AO3401A -> AO3407
out.replaceQ2 = await eda.sch_SourcePrimitiveComponent.replace({
  ...p5, primitiveId: 'bca02ad9651b920b',
  libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: 'AO3407'
});
// 2) KEY_3V5 label -> +PA35V
out.renameKey = await eda.sch_SourcePrimitiveAttribute.updateNetLabel({
  ...p5, primitiveId: 'f082d606a6563345', net: '+PA35V'
});
const p3 = await ctxOf('P3_MCU');
// 3) remove SW1 + connected wires
out.removeSW1 = await eda.sch_SourcePrimitiveComponent.remove({
  ...p3, primitiveId: '47312aacb68d588a', withWires: true
});
// 4) remaining USER_KEY label -> KEY_PA_MCU
out.renameUser = await eda.sch_SourcePrimitiveAttribute.updateNetLabel({
  ...p3, primitiveId: '70dfb6481b099a02', net: 'KEY_PA_MCU'
});
// 5) R25 pin2: remove +3V3 net flag, add KEY_PA net label at same point
out.remove3v3 = await eda.sch_SourcePrimitiveComponent.removeNetFlag({
  ...p3, primitiveId: 'b2eba285d0b37d78'
});
out.addKeyPa = await eda.sch_SourcePrimitiveAttribute.addNetLabel({
  ...p3, net: 'KEY_PA', x: 430, y: 540
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('settle', 2000, r));
// verify Q2 device + R25 nets via source get
const q2 = await eda.sch_SourcePrimitiveComponent.get({ ...p5, primitiveId: 'bca02ad9651b920b' });
out.q2 = q2.ok ? { subPartName: q2.value.subPartName, designator: q2.value.designator } : q2.error;
const r25 = await eda.sch_SourcePrimitiveComponent.get({ ...p3, primitiveId: '8373425d1a3cd28a' });
out.r25 = r25.ok ? { designator: r25.value.designator, pins: (r25.value.pins || []).map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) } : r25.error;
return out;
