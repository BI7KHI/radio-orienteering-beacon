const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = { move: {} };
for (const [id, x, y] of [
  ['b47940863626c378', 400, 600],   // C78
  ['b208d029570623f2', 400, 630],   // C79
  ['96182dcf8c3ad516', 430, 630],   // C80
  ['47dcfdf9df7871a2', 420, 750],   // R84
  ['cf7aeaf120844fc2', 480, 750]    // R85
]) {
  out.move[id] = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: id, x, y });
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 0, minY: 300, maxX: 800, maxY: 820 }, types: ['Component'] });
for (const e of (rr.value || [])) {
  if (!['U21','L13','C81','C77','C78','C79','C80','R83','R84','R85','R86','R14','R15','R6','C24'].includes(e.designator)) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
  out[e.designator] = d.ok ? { id: e.primitiveId, x: d.value.x, y: d.value.y, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) } : d.error;
}
return out;
