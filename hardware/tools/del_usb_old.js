// targeted wire delete/add on an explicit page (no template page-name guessing)
const PAGE = "P3_MCU";
const DELETE = ["10d2e746f2bbee50", "131133b58e4637cf", "3c942cc63355c3a5", "65b3fc21e00eea84", "65dae1af4f647209", "ab03dfcb866972ae", "addf726fc13a09da", "b3825927a0bea67a", "c4c97d7afcab9fb7", "c8a8adc2f45ec461", "cc822a77c3fe12d2", "d36f66ea8c07e97a", "e5c20930ebc8b6de", "ebf9f7f913316bd0", "f830524165406353"];
const ADDS = [];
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
