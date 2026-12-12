const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { p5: [], p6: [] };
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p5 = await ctxOf('P5_PA_3V5');
for (const [ref, id] of [['R64', '19d19d8b75f874b6'], ['R87', 'e327da4d5ac89dd0']]) {
  const r = await eda.sch_SourcePrimitiveComponent.remove({ ...p5, primitiveId: id, withWires: true });
  out.p5.push({ ref, r: r.ok ? r.value : r.error });
}
const p6 = await ctxOf('P6_Antenna');
const parts = [['R66', '2a7815936510794d'], ['R88', 'c9d153873415ba41'], ['C50', '5eaf044a81e52311'], ['C37', 'fa9bc6d633a3b975'], ['U9', '2d6f33533d1b7b49'], ['U8', '2a64d69a46b4ea78'], ['R62', 'db933ce205db9997'], ['R61', '10e8988ec8b2d32b'], ['D5', 'b1fffec8f3ef37de'], ['D4', 'b3b9feff2eed78ca']];
for (const [ref, id] of parts) {
  const r = await eda.sch_SourcePrimitiveComponent.remove({ ...p6, primitiveId: id, withWires: true });
  out.p6.push({ ref, r: r.ok ? r.value : r.error });
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
