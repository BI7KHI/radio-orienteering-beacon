const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
async function pageCtx(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w' + pageName, 800, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const ctx5 = await pageCtx('P5_PA_3V5');
const rr5 = await eda.sch_Document.getElementsInRegion({ ...ctx5, region: { minX: 380, minY: 380, maxX: 520, maxY: 500 } });
out.P5 = (rr5.value || []).map(e => ({ type: e.type, id: e.primitiveId || e.id, text: e.text, net: e.net, x: e.x, y: e.y, designator: e.designator }));
const ctx3 = await pageCtx('P3_MCU');
const rr3 = await eda.sch_Document.getElementsInRegion({ ...ctx3, region: { minX: 180, minY: 390, maxX: 480, maxY: 560 } });
out.P3 = (rr3.value || []).map(e => ({ type: e.type, id: e.primitiveId || e.id, text: e.text, net: e.net, x: e.x, y: e.y, designator: e.designator }));
return out;
