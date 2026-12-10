// device standardisation + NC pins + stale flag cleanup on P1_BMS
const SPEC = {"rebind": [], "nc": [["209cc0d2494925b4", [2]]], "delete": []};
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
