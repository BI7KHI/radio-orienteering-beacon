// Type-C = MCU power + programming: VBUS -> Schottky -> +5V (no direct 3V3 tie)
const PAGE = 'P3_MCU';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { ncCleared: 0, d3: null, stubs: 0, fail: [] };

// 1) clear the no-connect marks on the VBUS pins (they now feed D3)
const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: %USBID% });
if (g.ok) {
  for (const p of g.value) {
    if (String(p.pinName).toUpperCase() !== 'VBUS') continue;
    try {
      const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: %USBID%, pinId: p.pinId, noConnect: false });
      if (r.ok) out.ncCleared++; else out.fail.push('ncClear:' + r.error.code);
    } catch (e) { out.fail.push('ncClearEXC'); }
  }
}

// 2) Schottky from VBUS to the 5 V rail
try {
  const got = await eda.lib_Device.getByLcscIds('C2943878');
  const d = Array.isArray(got) ? got[0] : got;
  const a = await eda.sch_SourcePrimitiveComponent.add({
    ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
    x: 1000, y: 390, rotation: 0, mirror: false, designator: 'D3'
  });
  if (a.ok) out.d3 = a.value.primitiveId; else out.fail.push('d3:' + a.error.code);
} catch (e) { out.fail.push('d3EXC'); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

// 3) wiring: all VBUS pins join USB_VBUS_DEV, D3 cathode feeds +5V
const STUBS = %STUBS%;
for (const s of STUBS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net });
  if (r.ok) out.stubs++; else out.fail.push('stub:' + s.net + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
