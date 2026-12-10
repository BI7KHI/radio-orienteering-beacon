// 1) mark every unconnected pin as No-Connect  2) drop the dangling wire on P6
// 3) move L1 onto the 5-unit grid so NETOBJECTONGRID clears
const NCPINS = %NC%;          // [[page, compId, pinNumber], ...]
const DROPWIRES = %DROP%;     // [[page, wireId], ...]
const MOVE = %MOVE%;          // [[page, compId, lcsc], ...]

const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { nc: 0, ncFail: 0, dropped: 0, moved: 0, log: [] };

for (const [page, compId, pinNumber] of NCPINS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: compId });
  if (!g.ok) { out.ncFail++; continue; }
  const p = g.value.find(x => x.pinNumber === pinNumber);
  if (!p) { out.ncFail++; continue; }
  const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: compId, pinId: p.pinId, noConnect: true });
  if (r.ok) out.nc++; else out.ncFail++;
}

for (const [page, wireId] of DROPWIRES) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: wireId });
  if (r.ok) out.dropped++; else out.log.push('drop:' + r.error.code);
}

for (const [page, compId, lcsc] of MOVE) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  const g = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: compId });
  if (!g.ok) { out.log.push('moveget:' + g.error.code); continue; }
  const y = Math.round(g.value.y / 5) * 5;
  if (Math.abs(y - g.value.y) > 1e-6) {
    await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: compId, x: g.value.x, y });
    let d = null;
    try { const got = await eda.lib_Device.getByLcscIds(lcsc); d = Array.isArray(got) ? got[0] : got; } catch (e) {}
    if (d) {
      await eda.sch_SourcePrimitiveComponent.replace({
        ...ctx, primitiveId: compId, libraryUuid: d.symbol.libraryUuid, name: d.name
      });
    }
    out.moved++;
  }
}

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
