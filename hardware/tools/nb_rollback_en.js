const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P3_MCU' };
const out = {};
out.rmR89 = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: '371d3db77c8b65eb', withWires: true });
out.rmC82 = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: '621e9b10d3fb686d', withWires: true });
out.rmWire = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: '2c4da15ede6d0e63' });
for (const lid of ['7e7ddfd348aa6bf7']) {
  out['rm' + lid] = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: lid });
}
// restore U3.8 EN to +3V3
out.enWire = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[810, 740], [810, 750]], net: '+3V3' });
out.enLabel = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: '+3V3', x: 810, y: 740, rotation: 180 });
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
