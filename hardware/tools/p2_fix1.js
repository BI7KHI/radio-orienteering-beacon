const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P2_Power');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P2_Power' };
const out = {};
out.removeQ1 = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: 'ebafbf28e0e2df21', withWires: true });
out.removeD2 = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: 'd9969253b21827b1', withWires: true });
out.addQ1 = await eda.sch_SourcePrimitiveComponent.add({
  ...ctx, libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: 'AO3407',
  x: 175, y: 465, rotation: 180, mirror: true, designator: 'Q1'
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
const id = out.addQ1.value && out.addQ1.value.primitiveId;
const d = id ? await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id }) : null;
out.q1 = d && d.ok ? { id, x: d.value.x, y: d.value.y, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) } : (d ? d.error : null);
return out;
