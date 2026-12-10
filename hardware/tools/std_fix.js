// device standardisation + NC pins + stale flag cleanup on P1_BMS
const SPEC = {"rebind": [["5087dfa0ae131ae1", "C14663", "C7"], ["c8cbc7b6db172cec", "C14663", "C8"], ["1a40b120d39845c5", "C14663", "C48"], ["54efa70f7b106c4f", "C14663", "C43"], ["a3abba6a10dc1a2d", "C14663", "C44"], ["bb31e3d58e15ec1c", "C14663", "C46"], ["1e0f70f356eb3210", "C14663", "C47"], ["55851a0d74079c4c", "C25803", "R46"], ["1e24c312ce6b952b", "C25803", "R47"], ["42fcc078217312da", "C25803", "R50"], ["d1c987cc6aa2741e", "C4046643", "R41"], ["209cc0d2494925b4", "C124375", "J11"]], "nc": [["cfa26e8d0712fb5f", [1, 3, 6, 7, 31, 44, 45, 48]]], "delete": ["0b9d85e266501929", "8364e74a5a038345"]};
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { rebound: [], nc: [], deleted: [], fail: [] };

// 1) re-bind to the standard LCSC device (brings the standard footprint + supplier code)
for (const [id, lcsc, ref] of SPEC.rebind) {
  try {
    const got = await eda.lib_Device.getByLcscIds(lcsc);
    const d = Array.isArray(got) ? got[0] : got;
    if (!d || !d.symbol) { out.fail.push(ref + ':nodev:' + lcsc); continue; }
    const r = await eda.sch_SourcePrimitiveComponent.replace({
      ...ctx, primitiveId: id, libraryUuid: d.symbol.libraryUuid, name: d.name
    });
    if (r.ok) out.rebound.push(ref + '=' + lcsc); else out.fail.push(ref + ':' + r.error.code);
  } catch (e) { out.fail.push(ref + ':EXC:' + String(e.message).slice(0, 40)); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);

// 2) mark unused IP2368 pins as no-connect
for (const [id, pins] of SPEC.nc) {
  for (const pn of pins) {
    try {
      const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
      if (!g.ok) { out.fail.push('geo'); continue; }
      const p = g.value.find(x => String(x.pinNumber) === String(pn));
      if (!p) { out.fail.push('pin' + pn); continue; }
      const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: id, pinId: p.pinId, noConnect: true });
      if (r.ok) out.nc.push(pn); else out.fail.push('nc' + pn + ':' + r.error.code);
    } catch (e) { out.fail.push('ncEXC' + pn); }
  }
}

// 3) remove stale USB_VBUS net flags
for (const id of SPEC.delete) {
  const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.deleted.push(id.slice(0, 8)); else out.fail.push('del:' + r.error.code);
}

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
