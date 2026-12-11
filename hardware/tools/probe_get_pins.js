const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 800, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = {};
for (const [name, id] of Object.entries({ U10: '18439730cf71d3c8', R46: '55851a0d74079c4c' })) {
  try {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    out[name] = d.ok ? { keys: Object.keys(d.value), pinsType: typeof d.value.pins, pins: d.value.pins } : d.error;
  } catch (e) { out[name] = 'ERR ' + (e.code || String(e)); }
}
return out;
