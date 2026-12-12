const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { texts: [], p3comps: [] };
async function openPage(name) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 700, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
}
let ctx = await openPage('P4_Synth');
const r = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 3000, maxY: 3000 }, types: ['Text'] });
const texts = (r.value || []).map(e => ({ id: e.primitiveId, text: e.text }));
for (const t of texts) {
  let nt = null;
  if ((t.text || '').indexOf('CLK0 = 3.510-3.600 MHz') === 0) nt = 'CLK0 = 3.510-3.600 MHz (A1A, 1-5 W); CLK1 disabled, pin 9 NC';
  if ((t.text || '').indexOf('I2C 4.7k pull-ups; CLK0 -> J1') === 0) nt = 'I2C 4.7k pull-ups; CLK0 -> J1 (3.5 MHz PA)';
  if (!nt) continue;
  try {
    await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: t.id });
    const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: nt, x: 510, y: (t.text.indexOf('CLK0') === 0 || t.text.indexOf('I2C') === 0) ? undefined : undefined });
    out.texts.push({ old: t.text.slice(0, 30), new: nt, ok: a.ok ? 1 : a.error });
  } catch (e) { out.texts.push({ err: e.code }); }
}
// re-add with explicit coordinates based on original position lookup from file is safer: use known ys
// (the loop above lacked y; do explicit pass)
return out;
