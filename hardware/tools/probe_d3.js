const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
await eda.dmt_EditorControl.openDocument(page.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(page.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 800, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = {};
for (const [ref, id] of [['D3', '5a64926f6bc7ceed']]) {
  try { const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id }); out[ref] = g.ok ? g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y })) : g.error; } catch (e) { out[ref] = String(e); }
}
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 500, minY: 480, maxX: 700, maxY: 580 }, types: ['Wire', 'NetLabel'] });
out.region = (r.value || []).map(e => ({ t: e.type, net: e.net, line: e.line, x: e.x, y: e.y }));
return out;
