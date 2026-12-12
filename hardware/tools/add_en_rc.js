const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = {};
const pg = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P3_MCU' };
// disconnect EN from +3V3 (keep U3.3 +3V3 rail)
out.rmVertical = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: 'b1d4803d5c1f8b3d' });
out.rmLabel = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: '5ac5f57ed01d82b4' });
// EN_RC stub at U3.8
out.enWire = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[810, 740], [780, 740]], net: 'EN_RC' });
out.enLabel = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: 'EN_RC', x: 780, y: 740, rotation: 180 });
// R89 / C82 at free area top-right
async function addRC(ref, name, x, y, netTop, netBottom) {
  const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: LIB, name, x, y, rotation: 90, designator: ref });
  if (!a.ok) { out[ref] = a.error; return; }
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('s' + ref, 600, r));
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: a.value.primitiveId });
  if (!d.ok) { out[ref] = d.error; return; }
  const pins = d.value.pins.slice().sort((p1, p2) => p2.y - p1.y);
  out[ref] = { id: a.value.primitiveId, pins: pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) };
  const nets = [netTop, netBottom];
  for (let i = 0; i < 2; i++) {
    const p = pins[i];
    const ex = p.x, ey = p.y + (i === 0 ? 10 : -10);
    const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [ex, ey]], net: nets[i] });
    const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: nets[i], x: ex, y: ey, rotation: i === 0 ? 0 : 180 });
    out[ref][i ? 'bottom' : 'top'] = { w: w.ok, l: l.ok ? l.value : l.error };
  }
}
await addRC('R89', '0603WAF1002T5E', 700, 150, '+3V3', 'EN_RC');
await addRC('C82', 'CL10A105KB8NNNC', 740, 150, 'EN_RC', 'GND');
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
