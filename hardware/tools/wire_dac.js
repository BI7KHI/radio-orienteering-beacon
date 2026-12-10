// targeted wire delete/add on an explicit page (no template page-name guessing)
const PAGE = "P3_MCU";
const DELETE = ["f4f474f7abbae9cf"];
const ADDS = [{"net": "+3V3", "line": [[545, 155], [525, 155]]}, {"net": "I2C_SDA", "line": [[545, 195], [525, 195]]}, {"net": "I2C_SCL", "line": [[545, 205], [525, 205]]}, {"net": "GND", "line": [[545, 175], [525, 175]]}, {"net": "GND", "line": [[655, 155], [675, 155]]}, {"net": "TONE_1K", "line": [[655, 205], [675, 205]]}];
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
