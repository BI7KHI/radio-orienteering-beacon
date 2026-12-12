const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Component'] });
const comps = (r.value || []).map(e => ({ ref: e.designator, x: e.x, y: e.y, id: e.primitiveId }));
const ids = { U5: 'a796e981ab48e901', J5: '7e7c16bac0a8526f', R14: '87e831f1b6566944', R15: '9a8a485035140928', L4: 'bf55cbf1fc41a5da', R64: '19d19d8b75f874b6' };
const pins = {};
for (const [k, id] of Object.entries(ids)) {
  try { const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id }); if (g.ok) pins[k] = g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y })); } catch (e) {}
}
return { comps: comps.sort((a, b) => (a.ref || '').localeCompare(b.ref || '')), pins };
