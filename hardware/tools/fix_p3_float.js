// targeted wire delete/add on an explicit page (no template page-name guessing)
const PAGE = "P3_MCU";
const DELETE = [];
const ADDS = [{"net": "BAT_B+", "line": [[95, 640], [75, 640]]}, {"net": "BOOT_KEY", "line": [[245, 425], [225, 425]]}, {"net": "GND", "line": [[205, 405], [185, 405]]}, {"net": "USER_KEY", "line": [[245, 375], [225, 375]]}, {"net": "GND", "line": [[205, 355], [185, 355]]}, {"net": "GND", "line": [[165, 260], [145, 260]]}, {"net": "+3V3", "line": [[165, 220], [145, 220]]}];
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
