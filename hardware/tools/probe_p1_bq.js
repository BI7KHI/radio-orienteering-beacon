const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = { pins: {}, wires: [] };
const ids = { U10: '18439730cf71d3c8', Q10: '2a884b9441359afb', R46: '55851a0d74079c4c' };
for (const [ref, id] of Object.entries(ids)) {
  try { const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id }); out.pins[ref] = g.ok ? g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y })) : g.error; } catch (e) { out.pins[ref] = String(e); }
}
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Wire'] });
out.wires = (r.value || []).map(e => ({ id: e.primitiveId, net: e.net, line: e.line }));
return out;
