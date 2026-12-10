// replace the PTC by delete + add (replace() rejected the device)
const PAGE = 'P2_Power';
const OLD = "908ea7a7eeecec85";
const LCSC = "C9900015772";
const POS = [145, 400, 0];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: false, added: null, fail: [] };
const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: OLD });
out.removed = r.ok;
if (!r.ok) out.fail.push('rm:' + r.error.code);
else {
  try {
    const got = await eda.lib_Device.getByLcscIds(LCSC);
    const d = Array.isArray(got) ? got[0] : got;
    if (!d || !d.symbol) out.fail.push('nodev');
    else {
      const a = await eda.sch_SourcePrimitiveComponent.add({
        ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
        x: POS[0], y: POS[1], rotation: POS[2], mirror: false, designator: 'F1'
      });
      if (a.ok) out.added = a.value.primitiveId;
      else out.fail.push('add:' + a.error.code);
    }
  } catch (e) { out.fail.push('EXC:' + String(e.message).slice(0, 40)); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
