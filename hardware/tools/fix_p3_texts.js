const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 900, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P3_MCU' };
const out = [];
// remove obsolete MCP4725 note (overlapping) and rewrite the ESP32 note at the same spot
for (const id of ['34bf3922999ba99b', '77d1d0cb1257a652']) {
  try { await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: id }); out.push('rm ' + id); } catch (e) { out.push('err ' + id); }
}
try {
  const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: 30, y: 118, text: 'ESP32-C3-MINI-1: BLE config, 5-min cycle scheduler, OLED + 2 keys; Si5351A=0x60, OLED=0x3C' });
  out.push(a.ok ? 'added' : a.error);
} catch (e) { out.push(e.code); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
