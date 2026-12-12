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
const r5 = await eda.sch_Document.getElementsInRegion({ ...p5, region: { minX: 330, minY: 330, maxX: 540, maxY: 560 } });
out.P5 = (r5.value || []).map(e => ({ type: e.type, id: e.primitiveId || e.id, text: e.text, net: e.net, x: e.x, y: e.y, designator: e.designator }));
const p3 = await ctxOf('P3_MCU');
const r3 = await eda.sch_Document.getElementsInRegion({ ...p3, region: { minX: 180, minY: 380, maxX: 480, maxY: 560 } });
out.P3 = (r3.value || []).map(e => ({ type: e.type, id: e.primitiveId || e.id, text: e.text, net: e.net, x: e.x, y: e.y, designator: e.designator }));
return out;
