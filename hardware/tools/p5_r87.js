const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: '0819f05c4eef4c71ace90d822a990e87', name: '0603WAF1001T5E', x: 620, y: 330, rotation: 0, designator: 'R87' });
const out = { add: a.ok ? a.value : a.error, labels: [] };
if (a.ok) {
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 800, r));
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: a.value.primitiveId });
  out.pins = d.ok ? d.value.pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) : d.error;
  if (d.ok) {
    for (const p of d.value.pins) {
      const net = p.pinNumber === '1' ? 'TX_FWD' : 'GND';
      const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x: p.x, y: p.y, rotation: p.x < 620 ? 180 : 0 });
      out.labels.push(r.ok ? r.value : r.error);
    }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
