const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 1300, maxY: 900 }, types: ['Component'] });
const out = {};
for (const e of (rr.value || [])) {
  if (!['Q9', 'Q10', 'Q2', 'Q11'].includes(e.designator)) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: e.primitiveId });
  out[e.designator] = d.ok ? { id: e.primitiveId, x: d.value.x, y: d.value.y, rotation: d.value.rotation, mirror: d.value.mirror, pins: (d.value.pins || []).map(p => ({ num: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) } : d.error;
}
return out;
