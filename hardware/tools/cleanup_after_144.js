// Cleanup after 144 MHz removal: update P4/P7 page notes, remove leftover D8 ground flag on P7.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { p4: [], p7: [] };
async function openPage(name) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 800, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
}
async function replaceText(ctx, oldId, x, y, text) {
  try { await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: oldId }); } catch (e) {}
  try { const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, text, x, y }); return a.ok ? 1 : a.error; } catch (e) { return e.code; }
}
async function rmText(ctx, id) {
  try { const r = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: id }); return r.ok ? 1 : r.error; } catch (e) { return e.code; }
}

let ctx = await openPage('P4_Synth');
out.p4.push(await replaceText(ctx, '2690986b4c1126f9', 510, 273, 'CLK0 = 3.510-3.600 MHz (A1A, 1-5 W); CLK1 disabled (144 MHz section removed, pin 9 NC)'));
out.p4.push(await replaceText(ctx, '5ec45ac6296be514', 510, 207, 'I2C 4.7k pull-ups; CLK0 -> J1 for the 3.5 MHz PA stage'));

ctx = await openPage('P7_Antenna');
out.p7.push(await replaceText(ctx, 'a9a86f436f805b6c', 20, 200, 'ADC_VSWR_FWD / ADC_VSWR_REV -> P3 ADC; ANT_3V5 joins P5 LPF output (single band)'));
out.p7.push(await replaceText(ctx, '53eeb771c887ba63', 20, 288, 'J7 BNC 3.5 MHz: D7 SMBJ15A TVS surge clamp'));
out.p7.push(await rmText(ctx, '3042851ce9ef959f'));
// remove leftover D8 ground flag (185,340) and any wire ending there
const FLAG = '2ee4b4ec3c5af72f';
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 160, minY: 320, maxX: 210, maxY: 360 }, types: ['Wire'] });
for (const e of (rr.value || [])) {
  const hit = (e.line || []).some(pt => Math.abs(pt[0] - 185) < 0.5 && Math.abs(pt[1] - 340) < 0.5);
  if (hit) { try { await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: e.primitiveId }); out.p7.push('wire removed'); } catch (err) {} }
}
try { const r = await eda.sch_SourcePrimitiveComponent.removeNetFlag({ ...ctx, primitiveId: FLAG }); out.p7.push(r.ok ? 'flag removed' : r.error); } catch (e) { out.p7.push(e.code); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
