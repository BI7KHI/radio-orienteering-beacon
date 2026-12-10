// Re-route MOD_FB on-grid
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P6'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const log = {};
try { const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: '9484185f8738af8c' }); log.remove = r.ok ? r.value : r.error; }
catch (e) { log.remove = 'ERR ' + (e.code || String(e)); }
try {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[60, 270], [40, 270], [40, 260], [135, 260]], net: 'MOD_FB' });
  log.add = r.ok ? r.value : r.error;
} catch (e) { log.add = 'ERR ' + (e.code || String(e)); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return log;
