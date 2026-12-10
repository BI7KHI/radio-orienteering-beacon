// Swap BOOT_KEY(IO8) <-> ENC_A(IO9) so BOOT sits on the strapping BOOT pin GPIO9
// (ESP32-C3-MINI-1 datasheet 4.1: GPIO9 must be high for SPI boot; encoder contact can pull it low)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P3'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const log = {};
async function upd(id, net) {
  try {
    const r = await eda.sch_SourcePrimitiveAttribute.updateNetLabel({ ...ctx, primitiveId: id, net });
    return r.ok ? r.value : r.error;
  } catch (e) { return 'ERR ' + (e.code || String(e).slice(0, 80)); }
}
log.encA_to_boot = await upd('d1766b63dcf21bb3', 'BOOT_KEY');   // was ENC_A @ (745,620) pin IO9
log.boot_to_encA = await upd('508becf345e03609', 'ENC_A');       // was BOOT_KEY @ (745,630) pin IO8
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return log;
