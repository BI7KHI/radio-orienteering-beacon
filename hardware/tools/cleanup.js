// 1) mark every unconnected pin as No-Connect  2) drop the dangling wire on P6
// 3) move L1 onto the 5-unit grid so NETOBJECTONGRID clears
const NCPINS = [["P1_Power", "b3e4bc7b62e8e123", "4"], ["P2_MCU", "2c2d0e72afae33b0", "4"], ["P2_MCU", "2c2d0e72afae33b0", "5"], ["P2_MCU", "2c2d0e72afae33b0", "7"], ["P2_MCU", "2c2d0e72afae33b0", "9"], ["P2_MCU", "2c2d0e72afae33b0", "10"], ["P2_MCU", "2c2d0e72afae33b0", "13"], ["P2_MCU", "2c2d0e72afae33b0", "15"], ["P2_MCU", "2c2d0e72afae33b0", "16"], ["P2_MCU", "2c2d0e72afae33b0", "17"], ["P2_MCU", "2c2d0e72afae33b0", "18"], ["P2_MCU", "2c2d0e72afae33b0", "21"], ["P2_MCU", "2c2d0e72afae33b0", "22"], ["P2_MCU", "2c2d0e72afae33b0", "24"], ["P2_MCU", "2c2d0e72afae33b0", "25"], ["P2_MCU", "2c2d0e72afae33b0", "28"], ["P2_MCU", "2c2d0e72afae33b0", "29"], ["P2_MCU", "2c2d0e72afae33b0", "31"], ["P2_MCU", "2c2d0e72afae33b0", "32"], ["P2_MCU", "2c2d0e72afae33b0", "33"], ["P2_MCU", "2c2d0e72afae33b0", "34"], ["P2_MCU", "2c2d0e72afae33b0", "35"], ["P2_MCU", "c0a531897360fd4c", "4"], ["P2_MCU", "c0a531897360fd4c", "6"], ["P2_MCU", "c0a531897360fd4c", "7"], ["P2_MCU", "c0a531897360fd4c", "8"], ["P2_MCU", "c0a531897360fd4c", "9"], ["P2_MCU", "0016f36d8d7edc5c", "2"], ["P2_MCU", "b065dd4ab7ea9e69", "1"], ["P2_MCU", "b065dd4ab7ea9e69", "2"], ["P3_Synth", "764cb77abf2fdbb2", "6"], ["P4_PA_3V5", "6fdaa2112ead8ee2", "3"], ["P5_PA_144", "d4187130d32aaf3c", "2"], ["P5_PA_144", "37854b0ead55dc65", "1"], ["P5_PA_144", "37854b0ead55dc65", "2"], ["P5_PA_144", "8d33849db4faa2bf", "1"], ["P5_PA_144", "db543de204f8dabb", "4"], ["P5_PA_144", "fcebfedbb8ae0c3a", "1"], ["P6_Antenna", "027ecb4e589b8b07", "2"], ["P6_Antenna", "83d1f02c68e51a9d", "1"], ["P6_Antenna", "83d1f02c68e51a9d", "2"], ["P6_Antenna", "b3b9feff2eed78ca", "1"], ["P6_Antenna", "b3b9feff2eed78ca", "2"], ["P6_Antenna", "b1fffec8f3ef37de", "1"], ["P6_Antenna", "b1fffec8f3ef37de", "2"]];          // [[page, compId, pinNumber], ...]
const DROPWIRES = [["P6_Antenna", "5f4b347d43ee1ab8"]];     // [[page, wireId], ...]
const MOVE = [["P1_Power", "3caaef15d768a331", "C354632"]];          // [[page, compId, lcsc], ...]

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
