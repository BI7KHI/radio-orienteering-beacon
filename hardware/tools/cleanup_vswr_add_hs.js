const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const LIB = '0819f05c4eef4c71ace90d822a990e87';
const out = { p3: {}, p5: {}, p6: {}, texts: [] };
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
// P3: remove R90 and its ADC labels
const p3 = await ctxOf('P3_MCU');
out.p3.rmR90 = await eda.sch_SourcePrimitiveComponent.remove({ ...p3, primitiveId: '5d05722ecb0fd816', withWires: true });
const p3r = await eda.sch_Document.getElementsInRegion({ ...p3, region: { minX: -100, minY: -100, maxX: 1800, maxY: 1200 }, types: ['NetLabel'] });
for (const e of (p3r.value || [])) {
  if (e.net === 'ADC_VSWR_FWD' || e.net === 'ADC_VSWR_REV') {
    out.p3['rmLabel' + e.primitiveId] = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...p3, primitiveId: e.primitiveId });
  }
}
const dw = await eda.sch_SourcePrimitiveWire.remove({ ...p3, primitiveId: 'd9c19aec106a517a' });
out.p3.rmDangling = dw.ok ? dw.value : dw.error;
// P5: add heatsink HS1
const p5 = await ctxOf('P5_PA_3V5');
const hs = await eda.sch_SourcePrimitiveComponent.add({ ...p5, libraryUuid: LIB, name: 'FA-T220-25E', x: 450, y: 180, rotation: 0, designator: 'HS1' });
out.p5.addHS = hs.ok ? hs.value : hs.error;
if (hs.ok) {
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('hs', 700, r));
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...p5, primitiveId: hs.value.primitiveId });
  out.p5.hsPins = d.ok ? d.value.pins.map(p => ({ n: p.pinNumber, x: p.x, y: p.y })) : d.error;
  if (d.ok && d.value.pins.length) {
    for (const p of d.value.pins) {
      const w = await eda.sch_SourcePrimitiveWire.add({ ...p5, line: [[p.x, p.y], [p.x, p.y - 10]], net: 'GND' });
      const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p5, net: 'GND', x: p.x, y: p.y - 10, rotation: 180 });
      out.p5['pin' + p.pinNumber] = { w: w.ok, l: l.ok };
    }
  }
}
const note = await eda.sch_SourcePrimitiveText.add({ ...p5, x: 240, y: 235, text: 'HS1 FA-T220-25E TO-220 heatsink (C7466756); isolated pad; Rth_sa <= 10 C/W; thermal grease + M3 screw.' });
out.p5.note = note.ok ? note.value : note.error;
// P6: remove old VSWR notes and add new note
const p6 = await ctxOf('P6_Antenna');
const tr = await eda.sch_Document.getElementsInRegion({ ...p6, region: { minX: -100, minY: -100, maxX: 1800, maxY: 1200 }, types: ['Text'] });
for (const e of (tr.value || [])) {
  const txt = e.text || '';
  if (/VSWR|coupler|tandem|FWD|REV|TX_FWD|TX_REV/i.test(txt)) {
    const r = await eda.sch_SourcePrimitiveText.remove({ ...p6, primitiveId: e.primitiveId });
    out.p6['rm' + e.primitiveId] = { text: txt.slice(0, 80), r: r.ok };
  }
}
const n2 = await eda.sch_SourcePrimitiveText.add({ ...p6, x: 20, y: 230, text: 'VSWR measurement removed per design decision (2026-12-13): P6 is antenna port only (J7 + D7 SMBJ30A). RF power is set open-loop by PA FB injection; no FWD/REV detectors, U8/U9 removed. U3.5/U3.13 are NC.' });
out.p6.note = n2.ok ? n2.value : n2.error;
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
