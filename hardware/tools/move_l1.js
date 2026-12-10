// move L1 clear of U11 pin 37 (NTC) and re-stub it
const L1ID = "63cca257b1d7185e";
const DELETE = ["24cf5e9a784d5e2e", "1f2bd7e941df0fdb"];
const ADDS = [{"net": "LX_BUCK", "line": [[870, 420], [850, 420]]}, {"net": "LX_BOOST", "line": [[910, 420], [930, 420]]}];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = { removed: 0, added: 0, fail: [] };
for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id.slice(0, 8) + ':' + r.error.code);
}
const u = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: L1ID, x: 890, y: 420 });
out.moved = u.ok ? 1 : u.error.code;
try {
  const got = await eda.lib_Device.getByLcscIds('C354632');
  const d = Array.isArray(got) ? got[0] : got;
  if (d) {
    const r = await eda.sch_SourcePrimitiveComponent.replace({
      ...ctx, primitiveId: L1ID, libraryUuid: d.symbol.libraryUuid, name: d.name
    });
    out.rebound = r.ok;
  }
} catch (e) { out.rebound = 'EXC'; }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
for (const a of ADDS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: a.line, net: a.net });
  if (r.ok) out.added++; else out.fail.push('add:' + a.net + ':' + r.error.code);
}
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
