// GPIO re-allocation for ADC channels + DAC/PWM tone source
// ENC_A -> IO8 (IO9 is the BOOT strap), IO1/IO2 -> VSWR ADC, IO3 -> NTC, IO4 -> I2C SDA, IO6 -> buzzer
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { removed: 0, added: 0, fail: [] };

function ctxOf(page) { return { projectId: info.uuid, schematicName: b.schematic.name, pageName: page }; }

const KILL = [];   // [[page, groupId], ...]
const ADDS = [["P5_PA_3V5", "+12V", [50, 455], [30, 455]], ["P5_PA_3V5", "CLK_3V5", [165, 260], [145, 260]], ["P6_PA_144", "MOD_FB", [230, 340], [210, 340]], ["P6_PA_144", "GND", [210, 305], [190, 305]]];   // [[page, net, [x1,y1], [x2,y2]], ...]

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
