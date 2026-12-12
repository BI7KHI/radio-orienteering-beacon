// P3: GPIO21 (pad 31 / TXD0) -> PWM_35 for TPS54331 FB injection
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P3_MCU' };
const U3 = '1cd93c690491de29';
const out = { nc: null, stub: null };
let d = null;
for (let i = 0; i < 3; i++) {
  const r = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: U3 });
  if (r.ok && r.value && r.value.pins) { d = r.value; break; }
  await new Promise(rr => eda.sys_Timer.setTimeoutTimer('r' + i, 600, rr));
}
if (!d) return { err: 'U3 detail' };
const p = (d.pins || []).find(x => x.pinNumber === '31');
if (!p) return { err: 'pin31 not found' };
try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: U3, pinId: p.pinId, noConnect: false }); out.nc = r.ok ? 1 : r.error; } catch (e) { out.nc = e.code; }
const dx = (p.x >= d.x) ? 15 : -15;
try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net: 'PWM_35' }); out.stub = w.ok ? 1 : w.error; } catch (e) { out.stub = e.code; }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
