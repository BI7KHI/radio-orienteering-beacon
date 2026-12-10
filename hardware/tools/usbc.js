// 6-pin Type-C (USB-2.0 device port): D+/D-, CC1/CC2 5.1k to GND, VBUS unconnected
const PAGE = 'P3_MCU';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { comp: null, stubs: 0, nc: [], res: [], fail: [] };

// 1) place the Type-C receptacle
let usbId = null;
try {
  const got = await eda.lib_Device.getByLcscIds('C129019');
  const d = Array.isArray(got) ? got[0] : got;
  const a = await eda.sch_SourcePrimitiveComponent.add({
    ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
    x: 880, y: 370, rotation: 0, mirror: false, designator: 'USB1'
  });
  if (a.ok) { usbId = a.value.primitiveId; out.comp = usbId; } else out.fail.push('usb:' + a.error.code);
} catch (e) { out.fail.push('usbEXC'); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

// 2) stubs for the USB-2.0 signals and GND
const STUBS = [{"net": "USB_DP_EDGE", "line": [[940, 360], [960, 360]]}, {"net": "USB_DP_EDGE", "line": [[830, 370], [810, 370]]}, {"net": "USB_DM_EDGE", "line": [[940, 370], [960, 370]]}, {"net": "USB_DM_EDGE", "line": [[830, 360], [810, 360]]}, {"net": "USB_CC_DEV1", "line": [[940, 350], [960, 350]]}, {"net": "USB_CC_DEV2", "line": [[830, 380], [810, 380]]}, {"net": "GND", "line": [[830, 310], [810, 310]]}, {"net": "GND", "line": [[830, 420], [810, 420]]}, {"net": "GND", "line": [[940, 310], [960, 310]]}, {"net": "GND", "line": [[940, 420], [960, 420]]}, {"net": "GND", "line": [[880, 450], [880, 470]]}];
for (const s of STUBS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net });
  if (r.ok) out.stubs++; else out.fail.push('stub:' + s.net + ':' + r.error.code);
}

// 3) two 5.1k CC pull-downs
for (const [x, y, ref, net] of [[990, 350, 'R28', 'USB_CC_DEV1'], [990, 385, 'R29', 'USB_CC_DEV2']]) {
  try {
    const got = await eda.lib_Device.getByLcscIds('C269696');
    const d = Array.isArray(got) ? got[0] : got;
    const a = await eda.sch_SourcePrimitiveComponent.add({
      ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
      x, y, rotation: 90, mirror: false, designator: ref
    });
    if (!a.ok) { out.fail.push(ref + ':' + a.error.code); continue; }
    out.res.push(ref);
    // pin2 (top) -> CC, pin1 (bottom) -> GND
    for (const w of [[net, [x, y + 20], [x, y + 40]], ['GND', [x, y - 20], [x, y - 40]]]) {
      const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [w[1], w[2]], net: w[0] });
      if (!r.ok) out.fail.push('res-wire:' + w[0] + ':' + r.error.code);
    }
  } catch (e) { out.fail.push(ref + 'EXC'); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
