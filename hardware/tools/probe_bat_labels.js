const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
async function openPage(name) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 900, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
}
// P1 labels near BAT wire polylines (x 80..340, y 480..680)
let ctx = await openPage('P1_BMS');
let rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 60, minY: 460, maxX: 360, maxY: 700 }, types: ['NetLabel', 'Wire'] });
out.P1 = {
  labels: (rr.value || []).filter(e => e.type === 'NetLabel').map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y })),
  wires: (rr.value || []).filter(e => e.type === 'Wire').map(e => ({ id: e.primitiveId, net: e.net, line: e.line })),
};
// P5 D9 pin geometry
ctx = await openPage('P5_PA_3V5');
rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 400, minY: 300, maxX: 800, maxY: 600 }, types: ['Component'] });
const d9 = (rr.value || []).find(e => e.designator === 'D9');
out.P5 = {};
if (d9) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: d9.primitiveId });
  out.P5.d9 = g.ok ? { id: d9.primitiveId, x: d9.x, y: d9.y, pins: g.value.map(p => ({ num: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) } : g.error;
}
return out;
