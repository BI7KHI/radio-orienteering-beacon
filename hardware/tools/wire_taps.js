// GPIO re-allocation for ADC channels + DAC/PWM tone source
// ENC_A -> IO8 (IO9 is the BOOT strap), IO1/IO2 -> VSWR ADC, IO3 -> NTC, IO4 -> I2C SDA, IO6 -> buzzer
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { removed: 0, added: 0, fail: [] };

function ctxOf(page) { return { projectId: info.uuid, schematicName: b.schematic.name, pageName: page }; }

const KILL = [["P7_Antenna", "5fc9833b7340d320"], ["P7_Antenna", "83c7f89c60c698c9"]];   // [[page, groupId], ...]
const ADDS = [["P7_Antenna", "TX_FWD", [290, 515], [270, 515]], ["P7_Antenna", "TX_REV", [290, 380], [270, 380]], ["P7_Antenna", "TX_REV", [580, 560], [600, 560]], ["P7_Antenna", "ANT_144", [540, 560], [520, 560]], ["P7_Antenna", "TX_REV", [580, 300], [600, 300]], ["P7_Antenna", "ANT_3V5", [540, 300], [520, 300]], ["P6_PA_144", "TX_FWD", [580, 180], [600, 180]], ["P6_PA_144", "OUT_144", [540, 180], [520, 180]], ["P5_PA_3V5", "TX_FWD", [580, 180], [600, 180]], ["P5_PA_3V5", "RF_OUT", [540, 180], [520, 180]]];   // [[page, net, [x1,y1], [x2,y2]], ...]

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
