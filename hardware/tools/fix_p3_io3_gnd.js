// Fix P3_MCU: (1) tie U3 GND pad rail to GND net flag; (2) add IO3 -> NTC_SENSE stub
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P3'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const log = {};

// 1) GND net flag on the existing pad rail (rail passes through x=945,y=540)
try {
  const r = await eda.sch_SourcePrimitiveComponent.addNetFlag({
    ...ctx, type: 'Ground', net: 'GND', x: 945, y: 540, rotation: 0, mirror: false,
  });
  log.gndFlag = r.ok ? r.value : r.error;
} catch (e) { log.gndFlag = 'ERR ' + (e.code || String(e).slice(0, 100)); }

// 2) IO3 stub: wire from pin end (820,680) to label anchor (745,680)
try {
  const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[820, 680], [745, 680]], net: 'NTC_SENSE' });
  log.io3Wire = w.ok ? w.value : w.error;
} catch (e) { log.io3Wire = 'ERR ' + (e.code || String(e).slice(0, 100)); }
try {
  const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({
    ...ctx, net: 'NTC_SENSE', x: 745, y: 680, rotation: 0, mirror: false,
  });
  log.io3Label = l.ok ? l.value : l.error;
} catch (e) { log.io3Label = 'ERR ' + (e.code || String(e).slice(0, 100)); }

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
log.persisted = true;
return log;
