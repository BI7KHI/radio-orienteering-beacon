// targeted wire delete/add on an explicit page (no template page-name guessing)
const PAGE = "P3_MCU";
const DELETE = [];
const ADDS = [{"net": "BUZZ_DRV", "line": [[435, 460], [415, 460]]}, {"net": "ENC_SW", "line": [[435, 360], [415, 360]]}, {"net": "ENC_A", "line": [[435, 320], [415, 320]]}, {"net": "ENC_B", "line": [[435, 310], [415, 310]]}, {"net": "ENC_A", "line": [[290, 115], [270, 115]]}, {"net": "ENC_B", "line": [[310, 115], [330, 115]]}, {"net": "GND", "line": [[300, 115], [300, 95]]}, {"net": "ENC_SW", "line": [[290, 185], [270, 185]]}, {"net": "GND", "line": [[310, 185], [330, 185]]}, {"net": "GND", "line": [[265, 150], [245, 150]]}, {"net": "GND", "line": [[335, 150], [355, 150]]}, {"net": "ENC_A", "line": [[420, 180], [400, 180]]}, {"net": "+3V3", "line": [[420, 220], [420, 240]]}, {"net": "ENC_B", "line": [[460, 180], [440, 180]]}, {"net": "+3V3", "line": [[460, 220], [460, 240]]}, {"net": "ENC_SW", "line": [[500, 180], [480, 180]]}, {"net": "+3V3", "line": [[500, 220], [500, 240]]}, {"net": "ENC_A", "line": [[420, 140], [400, 140]]}, {"net": "GND", "line": [[420, 100], [420, 80]]}, {"net": "ENC_B", "line": [[460, 140], [480, 140]]}, {"net": "GND", "line": [[460, 100], [460, 80]]}, {"net": "ENC_SW", "line": [[500, 140], [520, 140]]}, {"net": "GND", "line": [[500, 100], [500, 80]]}, {"net": "+3V3", "line": [[620, 170], [600, 170]]}, {"net": "BZ_N", "line": [[620, 160], [640, 160]]}, {"net": "BZ_N", "line": [[670, 160], [690, 160]]}, {"net": "GND", "line": [[670, 120], [690, 120]]}, {"net": "BUZZER_B", "line": [[650, 140], [630, 140]]}, {"net": "BUZZER_B", "line": [[540, 160], [520, 160]]}, {"net": "BUZZ_DRV", "line": [[540, 120], [540, 100]]}, {"net": "I2C_SDA", "line": [[840, 120], [860, 120]]}, {"net": "I2C_SCL", "line": [[840, 140], [860, 140]]}, {"net": "+3V3", "line": [[840, 160], [860, 160]]}, {"net": "GND", "line": [[840, 180], [860, 180]]}];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, fail: [] };
for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id.slice(0, 8) + ':' + r.error.code);
}
for (const a of ADDS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: a.line, net: a.net });
  if (r.ok) out.added++; else out.fail.push('add:' + a.net + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
