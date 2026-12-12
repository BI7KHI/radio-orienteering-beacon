// Move the three P5 PWM notes into the empty bottom-left area (they overlapped the LPF row)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1300, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 1200, maxY: 1000 }, types: ['Text'] });
const out = { removed: 0, added: [] };
const NEW = [
  { x: 330, y: 238, text: 'PA power control: GPIO21 (P3 pad 31) -> PWM_35 -> R77 10k + C73 1uF LPF -> D9 1N4148W' },
  { x: 330, y: 223, text: '-> R79 22k -> FB_35 injection: Vout = 12.56 V (0%) ... ~4 V (100%) => 1-5 W' },
  { x: 330, y: 208, text: 'J5 removed: PA output net ANT_3V5 joins J7 BNC directly (single antenna port)' },
];
for (const e of (rr.value || [])) {
  const tx = e.text || '';
  if (tx.indexOf('PA power control:') === 0 || tx.indexOf('-> R79 22k -> FB_35') === 0 || tx.indexOf('J5 removed:') === 0) {
    try { await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: e.primitiveId }); out.removed++; } catch (err) {}
  }
}
for (const n of NEW) {
  try { const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: n.x, y: n.y, text: n.text }); out.added.push(a.ok ? 1 : a.error); } catch (e) { out.added.push(e.code); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
