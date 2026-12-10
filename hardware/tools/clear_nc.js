// clear no-connect marks on the two GPIOs that now drive the buzzer and encoder A
const PAGE = 'P3_MCU';
const COMP = "2c2d0e72afae33b0";
const PINS = [6, 20];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { cleared: [], fail: [] };
const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: COMP });
if (!g.ok) return { err: 'geo' };
for (const num of PINS) {
  const p = g.value.find(x => String(x.pinNumber) === String(num));
  if (!p) { out.fail.push('nopin' + num); continue; }
  try {
    const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: COMP, pinId: p.pinId, noConnect: false });
    if (r.ok) out.cleared.push(num); else out.fail.push('nc' + num + ':' + r.error.code);
  } catch (e) { out.fail.push('exc' + num); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
