const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = {};
out.removeQ2 = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: 'bca02ad9651b920b', withWires: true });
out.addQ2 = await eda.sch_SourcePrimitiveComponent.add({
  ...ctx, libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: 'AO3407',
  x: 370, y: 410, rotation: 180, designator: 'Q2'
});
out.addQ14 = await eda.sch_SourcePrimitiveComponent.add({
  ...ctx, libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: 'S9013',
  x: 400, y: 510, rotation: 0, designator: 'Q14'
});
out.addR82 = await eda.sch_SourcePrimitiveComponent.add({
  ...ctx, libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: '0603WAF1002T5E',
  x: 470, y: 510, rotation: 0, designator: 'R82'
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
for (const ref of ['Q2', 'Q14', 'R82']) {
  const id = ref === 'Q2' ? (out.addQ2.value && out.addQ2.value.primitiveId) : ref === 'Q14' ? (out.addQ14.value && out.addQ14.value.primitiveId) : (out.addR82.value && out.addR82.value.primitiveId);
  if (!id) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
  out[ref] = d.ok ? { id, x: d.value.x, y: d.value.y, pins: (d.value.pins || []).map(p => ({ n: p.pinNumber, name: p.pinName, x: p.x, y: p.y })) } : d.error;
}
return out;
