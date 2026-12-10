// Fix P3: MCP4725 A0 (U12 pin 6) must be HIGH -> I2C addr 0x61, avoid Si5351A 0x60 conflict.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P3'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const log = {};

// 1) remove old GND stub wire + its net label on U12.6 (615,270)
try {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: '78e64a130de787b3' });
  log.removeWire = r.ok ? r.value : r.error;
} catch (e) { log.removeWire = 'ERR ' + (e.code || String(e).slice(0, 100)); }
try {
  const r = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: 'e02cf0d9d27250ec' });
  log.removeLabel = r.ok ? r.value : r.error;
} catch (e) { log.removeLabel = 'ERR ' + (e.code || String(e).slice(0, 100)); }

// 2) tie A0 to +3V3: L-shaped wire (615,270) -> (590,270) -> (590,250)  [+3V3 label anchor]
try {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[615, 270], [590, 270], [590, 250]], net: '+3V3' });
  log.addWire = r.ok ? r.value : r.error;
} catch (e) { log.addWire = 'ERR ' + (e.code || String(e).slice(0, 100)); }

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return log;
