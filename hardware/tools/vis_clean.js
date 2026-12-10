// visual cleanup: move L1 clear of the NTC label, turn the R46 stub vertical
const PAGE = 'P1_BMS';
const L1ID = "63cca257b1d7185e";
const DELETE = ["821c8af8708fb116", "862ce5f320307fe3", "89acded9b3a8747f"];
const ADDS = [{"net": "LX_BUCK", "line": [[870, 390], [850, 390]]}, {"net": "LX_BOOST", "line": [[910, 390], [930, 390]]}, {"net": "NTC_TS", "line": [[900, 500], [900, 475]]}];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, fail: [] };
for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id.slice(0, 8) + ':' + r.error.code);
}
const u = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: L1ID, x: 890, y: 390 });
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
