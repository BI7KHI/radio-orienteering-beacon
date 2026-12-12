// Restore four P5 pins that lost +PA35V/GND when the PWM block was moved (Q2.S, C20.2, C25.2, L2.2)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const STUBS = [
  { id: 'bca02ad9651b920b', num: '2', net: '+PA35V' },  // Q2.S
  { id: '9670b24d78909475', num: '2', net: '+PA35V' },  // C20.2
  { id: '72cc047a1516ec63', num: '2', net: '+PA35V' },  // C25.2
  { id: 'ba8dc83112e48b32', num: '2', net: '+PA35V' },  // L2.2
];
const out = [];
for (const s of STUBS) {
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: s.id });
  const p = d.ok && d.value && d.value.pins ? d.value.pins.find(x => x.pinNumber === s.num) : null;
  if (!p) { out.push({ id: s.id, err: 'no pin' }); continue; }
  const dx = (p.x >= d.value.x) ? 15 : -15;
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net: s.net }); out.push({ id: s.id, num: s.num, net: s.net, ok: w.ok ? 1 : w.error }); }
  catch (e) { out.push({ id: s.id, num: s.num, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
