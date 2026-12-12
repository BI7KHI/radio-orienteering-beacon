const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { labels: [], wires: [], rm: null };
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p3 = await ctxOf('P3_MCU');
out.rm = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...p3, primitiveId: 'e81d0e727d3a3423' });
out.labels.push(await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p3, net: 'KEY_PA_MCU', x: 735, y: 730, rotation: 0 }));
const w = await eda.sch_SourcePrimitiveWire.add({ ...p3, line: [[810, 740], [780, 740]], net: 'EN_RC' });
out.wires.push(w);
out.labels.push(await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p3, net: 'EN_RC', x: 780, y: 740, rotation: 180 }));
const p5 = await ctxOf('P5_PA_3V5');
for (const [net, x, y] of [['LPF1', 460, 300], ['LPF1', 485, 300], ['LPF3', 595, 300], ['LPF3', 620, 300]]) {
  out.labels.push(await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p5, net, x, y, rotation: 0 }));
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
