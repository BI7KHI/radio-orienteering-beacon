// Add explanatory notes: P5 PWM injection + single BNC, P3 GPIO21 PWM
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { p5: [], p3: [] };
async function openPage(name) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 800, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
}
let ctx = await openPage('P5_PA_3V5');
for (const t of [
  { x: 420, y: 310, text: 'PA power control: GPIO21 (P3 pad 31) -> PWM_35 -> R77 10k + C73 1uF LPF -> D9 1N4148W' },
  { x: 420, y: 295, text: '-> R79 22k -> FB_35 injection: Vout = 12.56 V (0%) ... ~4 V (100%) => 1-5 W' },
  { x: 420, y: 280, text: 'J5 removed: PA output net ANT_3V5 joins J7 BNC directly (single antenna port)' },
]) {
  try { const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: t.x, y: t.y, text: t.text }); out.p5.push(a.ok ? 1 : a.error); } catch (e) { out.p5.push(e.code); }
}
ctx = await openPage('P3_MCU');
try { const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: 30, y: 162, text: 'GPIO21 (TXD0, pad 31) = PWM_35 -> TPS54331 FB injection (PA power 1-5 W)' }); out.p3.push(a.ok ? 1 : a.error); } catch (e) { out.p3.push(e.code); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
