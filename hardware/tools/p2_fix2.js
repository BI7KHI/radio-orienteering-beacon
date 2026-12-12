const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P2_Power');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P2_Power' };
await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: '521509e74c94106c', withWires: true });
const a = await eda.sch_SourcePrimitiveComponent.add({
  ...ctx, libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: 'AO3407',
  x: 175, y: 465, rotation: 0, mirror: true, designator: 'Q1'
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
const id = a.value.primitiveId;
const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
return { add: a, q1: d.ok ? { id, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) } : d.error };
