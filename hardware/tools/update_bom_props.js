// Update BOM-facing properties of drop-in replacements (same package/pinout):
//   U5 TPS54331DRG4(C2071648) -> TPS54331DR(C9865)
//   Q8 IRF510(C3290480)        -> IRF510PBF(C727603)
// Symbol/footprint/device UUIDs are kept as-is so the drawn schematic does not change.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ITEMS = [
  { page: 'P5_PA_3V5', ref: 'U5', id: 'a796e981ab48e901', lcsc: 'C9865' },
  { page: 'P5_PA_3V5', ref: 'Q8', id: '283998d838ff144d', lcsc: 'C727603' },
];
const KEEP = ['Symbol', 'Footprint', 'Device', '3D Model', '3D Model Title', '3D Model Transform', 'Designator', 'Name', 'Value'];
const out = [];
for (const it of ITEMS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: it.page };
  const rec = { ref: it.ref };
  let cur = null, dev = null;
  try { const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: it.id }); cur = d.ok ? d.value : null; } catch (e) { rec.err = 'get'; }
  try { dev = await eda.lib_Device.getByLcscIds(it.lcsc); } catch (e) { rec.err = 'lookup'; }
  if (!cur || !dev) { out.push(rec); continue; }
  const props = Object.assign({}, cur.properties || {});
  const np = dev.otherProperty || {};
  for (const k of ['Supplier Part', 'Manufacturer', 'Manufacturer Part', 'Supplier Footprint', 'LCSC Part Name', 'Datasheet', 'Description', 'JLCPCB Part Class', 'Supplier']) {
    if (np[k]) props[k] = np[k];
  }
  // keep the drawn symbol/footprint/device binding
  for (const k of KEEP) {
    if (cur.properties && cur.properties[k] !== undefined) props[k] = cur.properties[k];
  }
  rec.newPart = np['Manufacturer Part'];
  try {
    const r = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: it.id, properties: props });
    rec.update = r.ok ? 1 : r.error;
  } catch (e) { rec.update = 'ERR ' + (e.code || String(e)); }
  out.push(rec);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
