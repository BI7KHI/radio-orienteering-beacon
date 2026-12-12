const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { rebind: {}, labels: [] };
// rebind moved components (update() lost device/footprint binding)
const rebind = async (id, name) => {
  const r = await eda.sch_SourcePrimitiveComponent.replace({ ...ctx, primitiveId: id, libraryUuid: LIB, name });
  out.rebind[id] = r.ok ? r.value : r.error;
};
await rebind('b47940863626c378', 'CL21A475KAQNNNE');   // C78
await rebind('b208d029570623f2', 'CC0603KRX7R9BB104'); // C79
await rebind('96182dcf8c3ad516', 'CC0603KRX7R9BB104'); // C80
await rebind('47dcfdf9df7871a2', '0603WAF1003T5E');    // R84
await rebind('cf7aeaf120844fc2', '0603WAF2202T5E');    // R85
await rebind('191a8533047f9d05', 'CL21A106KAYNNNE');   // C81
// Q14 collector wire + label
const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[410, 530], [430, 530]], net: 'GATE_KEY' });
const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'GATE_KEY', x: 430, y: 530, rotation: 0 });
out.q14 = { w: w.ok, l: l.ok ? l.value : l.error };
// remove wrong C20/C25 labels in area
const lr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 210, minY: 470, maxX: 330, maxY: 540 }, types: ['NetLabel'] });
for (const e of (lr.value || [])) await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: e.primitiveId || e.id });
// add correct labels at C20/C25 pins
for (const [net, x, y] of [['GND', 250, 485], ['+PA35V', 250, 525], ['GND', 285, 485], ['+PA35V', 285, 525]]) {
  const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x, y, rotation: 0 });
  out.labels.push(r.ok ? r.value : r.error);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
