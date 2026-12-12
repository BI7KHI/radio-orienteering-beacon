const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P3_MCU' };
const out = {};
out.rmWire = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: '8092ca3605dda91b' });
// U3.30 stub
out.w1 = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[810, 730], [790, 730]], net: 'KEY_PA_MCU' });
out.l1 = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'KEY_PA_MCU', x: 790, y: 730, rotation: 180 });
// R25.1 stub
out.w2 = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[430, 500], [450, 500]], net: 'KEY_PA_MCU' });
out.l2 = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'KEY_PA_MCU', x: 450, y: 500, rotation: 0 });
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
