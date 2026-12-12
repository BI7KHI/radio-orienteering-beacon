const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P6_Antenna' };
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { remove: null, add: null, pins: null, labels: [] };
out.remove = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: '027ecb4e589b8b07', withWires: true });
const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: LIB, name: 'SMBJ30A_C113998', x: 340, y: 395, rotation: 0, designator: 'D7' });
out.add = a.ok ? a.value : a.error;
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
if (a.ok) {
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: a.value.primitiveId });
  out.pins = d.ok ? (d.value.pins || []).map(p => ({ n: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) : d.error;
  if (d.ok) {
    const pins = d.value.pins || [];
    const k = pins.find(p => (p.pinName || '').toUpperCase() === 'K');
    const anode = pins.find(p => (p.pinName || '').toUpperCase() === 'A');
    if (k) out.labels.push(await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'ANT_3V5', x: k.x, y: k.y, rotation: 0 }));
    if (anode) out.labels.push(await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'GND', x: anode.x, y: anode.y, rotation: 0 }));
  }
}
// R88: pin2 GND, pin1 TX_REV
out.labels.push(await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'GND', x: 510, y: 415, rotation: 0 }));
out.labels.push(await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'TX_REV', x: 470, y: 415, rotation: 180 }));
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
