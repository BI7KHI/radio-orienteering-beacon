const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { rm: {}, add: {}, pins: {}, labels: [] };
for (const [ref, id, x, y] of [['C13', '21d5ff0611798e5b', 595, 270], ['C28', 'dbdefe337db6b6f2', 460, 270]]) {
  out.rm[ref] = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: id, withWires: true });
  const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: LIB, name: 'GRM1885C1H122JA01D', x, y, rotation: 0, designator: ref });
  out.add[ref] = a.ok ? a.value : a.error;
  if (a.ok) {
    await new Promise(r => eda.sys_Timer.setTimeoutTimer('s' + ref, 600, r));
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: a.value.primitiveId });
    out.pins[ref] = d.ok ? d.value.pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) : d.error;
    if (d.ok) {
      for (const p of d.value.pins) {
        const net = p.pinNumber === '1' ? 'GND' : (ref === 'C13' ? 'LPF3' : 'LPF1');
        const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x: p.x, y: p.y, rotation: 0 });
        out.labels.push(l.ok ? l.value : l.error);
      }
    }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
