// Probe P1 (only P1 open): components with anchors, pins, and all wires/labels inventory
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  if (p.name !== 'P1_BMS') { await eda.dmt_EditorControl.closeDocument(p.uuid).catch(() => {}); }
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('c', 1200, r));
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: pg.name };
const out = { comps: [], regions: {} };
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Component', 'Wire', 'NetLabel'] });
const els = r.value || [];
const byComp = {};
for (const e of els) {
  if (e.type === 'Component') byComp[e.primitiveId] = { id: e.primitiveId, ref: e.designator, x: e.x, y: e.y, rotation: e.rotation, mirror: e.mirror };
}
out.wires = els.filter(e => e.type === 'Wire').map(e => ({ id: e.primitiveId, net: e.net, line: e.line }));
out.labels = els.filter(e => e.type === 'NetLabel').map(e => ({ id: e.primitiveId, net: e.net, x: e.x, y: e.y, parentId: e.parentId }));
// pins for the components we will touch + a few anchors
const IDS = Object.keys(byComp);
for (const id of IDS) {
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
    if (g.ok) out.comps.push({ ...byComp[id], pins: g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y })) });
  } catch (e) {}
}
return out;
