const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = {};
for (const [ref, id, x, y, sig] of [['C13', '11d1d8f1aa5b8918', 595, 270, 'LPF3'], ['C28', '5539a1b77550e59c', 460, 270, 'LPF1']]) {
  await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: id, withWires: true });
  const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: LIB, name: 'GRM1885C1H122JA01D', x, y, rotation: 90, designator: ref });
  if (!a.ok) { out[ref] = a.error; continue; }
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('s' + ref, 600, r));
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: a.value.primitiveId });
  out[ref] = { add: a.value, pins: d.ok ? d.value.pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) : d.error };
  if (d.ok) {
    const ps = d.value.pins.slice().sort((p1, p2) => p2.y - p1.y);
    // top pin -> GND, bottom pin -> signal
    const l1 = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'GND', x: ps[0].x, y: ps[0].y, rotation: 180 });
    const l2 = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: sig, x: ps[1].x, y: ps[1].y, rotation: 0 });
    out[ref].labels = [l1.ok, l2.ok];
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
