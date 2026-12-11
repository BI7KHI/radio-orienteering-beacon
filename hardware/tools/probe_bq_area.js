const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 240, minY: 680, maxX: 400, maxY: 760 }, types: ['Component', 'Wire'] });
const comps = (r.value || []).filter(e => e.type === 'Component').map(e => ({ ref: e.designator, x: e.x, y: e.y, id: e.primitiveId }));
const wires = (r.value || []).filter(e => e.type === 'Wire').map(e => ({ net: e.net, line: e.line }));
const pins = {};
for (const c of comps) {
  try { const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: c.id }); if (g.ok) pins[c.ref] = g.value.map(p => ({ num: p.pinNumber, x: p.x, y: p.y })); } catch (e) {}
}
return { comps, pins, wires };
