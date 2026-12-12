const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
// fix D7 cathode label
const pg6 = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
await eda.dmt_EditorControl.openDocument(pg6.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg6.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx6 = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P6_Antenna' };
out.d7ant = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx6, net: 'ANT_3V5', x: 320, y: 395, rotation: 180 });
// P5 R64 probe/replace
const pg5 = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg5.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg5.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx5 = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx5, region: { minX: 500, minY: 300, maxX: 800, maxY: 500 }, types: ['Component'] });
for (const e of (rr.value || [])) {
  if (e.designator !== 'R64') continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx5, primitiveId: e.primitiveId });
  out.r64 = d.ok ? { id: e.primitiveId, x: d.value.x, y: d.value.y, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) } : d.error;
  out.r64replace = await eda.sch_SourcePrimitiveComponent.replace({ ...ctx5, primitiveId: e.primitiveId, libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: '0603WAF1003T5E' });
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
