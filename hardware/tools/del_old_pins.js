// targeted wire delete/add on an explicit page (no template page-name guessing)
const PAGE = "P3_MCU";
const DELETE = ["20ae0a98afb9e555", "86f2a4a2c913c298", "982c52913ceb7389", "a6704d57326b4f22", "c163e4b0b618a9ab", "db2729e9fe6b7cef", "fbceea211b858252"];
const ADDS = [{"net": "NTC_SENSE", "line": [[110, 535], [90, 535]]}];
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
