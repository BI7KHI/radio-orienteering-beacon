// battery ladder: move 8 parts onto 4 rails, drop their old stubs, draw rails + taps
const MOVES = %MOVES%;
const OLD_PINS = %OLDPINS%;
const WIRES = %WIRES%;
const STUBS = %STUBS%;
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { moved: 0, dropped: 0, wires: 0, stubs: 0, fail: [] };

for (const [id, x, y, lcsc, ref] of MOVES) {
  const u = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: id, x, y });
  if (!u.ok) { out.fail.push(ref + ':move:' + u.error.code); continue; }
  let d = null;
  try { const got = await eda.lib_Device.getByLcscIds(lcsc); d = Array.isArray(got) ? got[0] : got; } catch (e) {}
  if (d) {
    await eda.sch_SourcePrimitiveComponent.replace({ ...ctx, primitiveId: id, libraryUuid: d.symbol.libraryUuid, name: d.name });
  }
  out.moved++;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

for (const gid of OLD_PINS) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: gid });
  if (r.ok) out.dropped++; else out.fail.push('drop:' + r.error.code);
}
for (const w of WIRES) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: w.line, net: w.net });
  if (r.ok) out.wires++; else out.fail.push('wire:' + w.net + ':' + r.error.code);
}
for (const s of STUBS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net });
  if (r.ok) out.stubs++; else out.fail.push('stub:' + s.net + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
