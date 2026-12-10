// GPIO re-allocation for ADC channels + DAC/PWM tone source
// ENC_A -> IO8 (IO9 is the BOOT strap), IO1/IO2 -> VSWR ADC, IO3 -> NTC, IO4 -> I2C SDA, IO6 -> buzzer
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { removed: 0, added: 0, fail: [] };

function ctxOf(page) { return { projectId: info.uuid, schematicName: b.schematic.name, pageName: page }; }

const KILL = [["P3_MCU", "20ae0a98afb9"], ["P3_MCU", "982c52913ceb"], ["P3_MCU", "c163e4b0b618"], ["P3_MCU", "db2729e9fe6b"]];   // [[page, groupId], ...]
const ADDS = [["P3_MCU", "ENC_A", [260, 515], [210, 515]], ["P3_MCU", "ADC_VSWR_FWD", [260, 605], [210, 605]], ["P3_MCU", "ADC_VSWR_REV", [260, 685], [210, 685]], ["P3_MCU", "NTC_SENSE", [260, 675], [210, 675]], ["P3_MCU", "NTC_SENSE", [110, 535], [90, 535]], ["P3_MCU", "I2C_SDA", [260, 555], [210, 555]], ["P3_MCU", "BUZZ_DRV", [260, 535], [210, 535]], ["P3_MCU", "TONE_1K", [350, 500], [390, 500]], ["P6_PA_144", "TONE_1K", [65, 270], [45, 270]]];   // [[page, net, [x1,y1], [x2,y2]], ...]

for (const [page, id] of KILL) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctxOf(page), primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + page + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
for (const [page, net, a, c] of ADDS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctxOf(page), line: [a, c], net });
  if (r.ok) out.added++; else out.fail.push('add:' + page + ':' + net + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
