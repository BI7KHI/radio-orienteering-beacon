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
// P2: F1 pins + wires/labels near y=400
let ctx = await openPage('P2_Power');
let rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 4000, maxY: 4000 }, types: ['Component', 'Wire', 'NetLabel'] });
let els = rr.value || [];
const f1 = els.find(e => e.type === 'Component' && e.designator === 'F1');
out.P2 = { comps: els.filter(e => e.type === 'Component').map(e => ({ ref: e.designator, x: e.x, y: e.y })),
  f1: f1 ? { id: f1.primitiveId, x: f1.x, y: f1.y } : null,
  wires: els.filter(e => e.type === 'Wire' && e.line && e.line.some(p => Math.abs(p[1] - 400) < 40)).map(e => ({ id: e.primitiveId, net: e.net, line: e.line })),
  labels: els.filter(e => e.type === 'NetLabel' && Math.abs((e.y || 0) - 400) < 60).map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y })) };
if (f1) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: f1.primitiveId });
  out.P2.f1pins = g.ok ? g.value.map(p => ({ num: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) : g.error;
}
// P1: Q11 pins + wires near Q11
ctx = await openPage('P1_BMS');
rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 4000, maxY: 4000 }, types: ['Component', 'Wire', 'NetLabel'] });
els = rr.value || [];
const q11 = els.find(e => e.type === 'Component' && e.designator === 'Q11');
out.P1 = { q11: q11 ? { id: q11.primitiveId, x: q11.x, y: q11.y } : null,
  wires: els.filter(e => e.type === 'Wire' && e.line && e.line.some(p => Math.abs(p[0] - 240) < 80 && Math.abs(p[1] - 320) < 120)).map(e => ({ id: e.primitiveId, net: e.net, line: e.line })),
  labels: els.filter(e => e.type === 'NetLabel' && Math.abs((e.x || 0) - 240) < 100 && Math.abs((e.y || 0) - 320) < 150).map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y })) };
if (q11) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: q11.primitiveId });
  out.P1.q11pins = g.ok ? g.value.map(p => ({ num: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) : g.error;
}
// P5: D9/R79/R78/C73 pins + wires/labels near (610,470)
ctx = await openPage('P5_PA_3V5');
rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 4000, maxY: 4000 }, types: ['Component', 'Wire', 'NetLabel'] });
els = rr.value || [];
out.P5 = { comps: els.filter(e => e.type === 'Component' && ['D9','R79','R78','C73','R77','C74'].includes(e.designator)).map(e => ({ ref: e.designator, x: e.x, y: e.y })),
  wires: els.filter(e => e.type === 'Wire' && e.line && e.line.some(p => Math.abs(p[0] - 620) < 160 && Math.abs(p[1] - 470) < 120)).map(e => ({ id: e.primitiveId, net: e.net, line: e.line })),
  labels: els.filter(e => e.type === 'NetLabel' && Math.abs((e.x || 0) - 620) < 180 && Math.abs((e.y || 0) - 470) < 140).map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y })) };
return out;
