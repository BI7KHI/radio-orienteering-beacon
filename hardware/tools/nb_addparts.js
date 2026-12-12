const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { parts: [], labels: [], removed: [] };
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
async function addWired(ctx, ref, name, x, y, rot, net1, net2) {
  const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: LIB, name, x, y, rotation: rot, designator: ref });
  if (!a.ok) { out.parts.push({ ref, err: a.error }); return; }
  out.parts.push({ ref, id: a.value.primitiveId });
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('s' + ref, 500, r));
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: a.value.primitiveId });
  if (!d.ok) return;
  const pins = d.value.pins;
  const nets = [net1, net2];
  for (let i = 0; i < pins.length && i < 2; i++) {
    const p = pins[i];
    const dx = p.x - x, dy = p.y - y;
    let ex = p.x, ey = p.y;
    if (Math.abs(dx) >= Math.abs(dy)) ex = p.x + (dx >= 0 ? 10 : -10);
    else ey = p.y + (dy >= 0 ? 10 : -10);
    const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [ex, ey]], net: nets[i] });
    const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net: nets[i], x: ex, y: ey, rotation: ex < p.x ? 180 : 0 });
    out.labels.push({ ref, pin: i + 1, net: nets[i], w: w.ok, l: l.ok ? l.value : l.error });
  }
}
const p3 = await ctxOf('P3_MCU');
await addWired(p3, 'D10', '1N4148W', 380, 300, 0, '+3V3', 'BZ_N');
await addWired(p3, 'R89', '0603WAF1002T5E', 760, 760, 90, '+3V3', 'EN_RC');
await addWired(p3, 'C82', 'CC0603KRX7R9BB104', 790, 760, 90, 'EN_RC', 'GND');
await addWired(p3, 'R90', '0603WAF1002T5E', 760, 690, 0, 'ADC_VSWR_REV', '+3V3');
// remove U3.8 +3V3 wire and add EN_RC label at pin
const wr = await eda.sch_Document.getElementsInRegion({ ...p3, region: { minX: 795, minY: 735, maxX: 825, maxY: 745 }, types: ['Wire'] });
for (const e of (wr.value || [])) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...p3, primitiveId: e.primitiveId || e.id });
  out.removed.push(r.ok);
}
const le = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p3, net: 'EN_RC', x: 810, y: 740, rotation: 180 });
out.labels.push({ ref: 'U3.8', net: 'EN_RC', l: le.ok ? le.value : le.error });
const p4 = await ctxOf('P4_Synth');
await addWired(p4, 'C83', 'GCM1885C1H4R7CA16D', 220, 320, 90, 'GND', 'XA_25M');
await addWired(p4, 'C84', 'GCM1885C1H4R7CA16D', 220, 410, 90, 'GND', 'XB_25M');
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
