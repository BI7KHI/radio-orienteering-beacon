// Dump P6 pins with ONLY P6 open (canvas frame authority)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ITEMS = %ITEMS%;
for (const p of (b.schematic.page || [])) {
  if (p.name !== 'P6_PA_144') await eda.dmt_EditorControl.closeDocument(p.uuid).catch(() => {});
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('c', 1200, r));
const pg = (b.schematic.page || []).find(p => p.name === 'P6_PA_144');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: pg.name };
const out = [];
for (const it of ITEMS) {
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: it.id });
    if (g.ok) out.push({ page: 'P6_PA_144', ref: it.ref, id: it.id, pins: g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y, side: p.side, pinId: p.pinId })) });
  } catch (e) {}
}
return out;
