
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const SWAPS = [{"page": "P5_PA_3V5", "ref": "U5", "id": "a796e981ab48e901", "oldLcsc": "C2071648", "newLcsc": "C9865"}, {"page": "P5_PA_3V5", "ref": "Q8", "id": "283998d838ff144d", "oldLcsc": "C3290480", "newLcsc": "C727603"}, {"page": "P3_MCU", "ref": "Q13", "id": "49c3349b640da5ed", "oldLcsc": "C2931719", "newLcsc": "C239009"}, {"page": "P5_PA_3V5", "ref": "L2", "id": "1a60aa470a62a108", "oldLcsc": "C83454", "newLcsc": "C341068"}, {"page": "P5_PA_3V5", "ref": "L6", "id": "59a27768f597a8ed", "oldLcsc": "C316351", "newLcsc": "C7497118"}, {"page": "P3_MCU", "ref": "RT1", "id": "456dec060aec4b8c", "oldLcsc": "C700826", "newLcsc": "C20612968"}, {"page": "P1_BMS", "ref": "RT2", "id": "7036692a26c68314", "oldLcsc": "C700826", "newLcsc": "C20612968"}, {"page": "P2_Power", "ref": "F1", "id": "76cf770ba8213b01", "oldLcsc": "C9900015772", "newLcsc": "C720185"}];
const out = [];
for (const s of SWAPS) {
  const pg = (b.schematic.page || []).find(p => p.name === s.page);
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: s.page };
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(s.newLcsc); } catch (e) { out.push({ ref: s.ref, err: 'lookup ' + (e.code || e) }); continue; }
  if (!dev || !dev.name) { out.push({ ref: s.ref, err: 'device not found ' + s.newLcsc }); continue; }
  try {
    const r = await eda.sch_SourcePrimitiveComponent.replace({ ...ctx, primitiveId: s.id, libraryUuid: dev.libraryUuid, name: dev.name });
    out.push({ ref: s.ref, ok: r.ok ? r.value : r.error, dev: dev.name });
  } catch (e) { out.push({ ref: s.ref, err: e.code || String(e) }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return out;
