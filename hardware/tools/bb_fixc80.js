const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = { move: null, removed: 0, added: [] };
out.move = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: '96182dcf8c3ad516', x: 640, y: 700 });
// remove net labels / wires near C80 old+new
for (const [types, region] of [['NetLabel', { minX: 430, minY: 660, maxX: 700, maxY: 740 }], ['Wire', { minX: 430, minY: 660, maxX: 700, maxY: 740 }]]) {
  const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region, types });
  for (const e of (r.value || [])) {
    if (types === 'NetLabel') await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: e.primitiveId || e.id });
    else await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: e.primitiveId || e.id });
    out.removed++;
  }
}
// add C80 labels: pin1 620,700 BT2_BB ; pin2 660,700 SW2_BB
for (const [net, x, y, rot] of [['BT2_BB', 620, 700, 0], ['SW2_BB', 660, 700, 180]]) {
  const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x, y, rotation: rot });
  out.added.push({ net, x, y, r: r.ok ? r.value : r.error });
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
