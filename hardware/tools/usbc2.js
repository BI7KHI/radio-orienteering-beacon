// finish the Type-C swap: remove the placeholder, place the 6P Type-C, mark unused pins NC
const PAGE = 'P3_MCU';
const OLD = "7bdf910ace931db4";
const NCNAMES = ["VBUS", "SSTX", "SSRX", "SUB1", "SUB2"];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: false, added: null, nc: [], fail: [] };

const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: OLD });
out.removed = r.ok;
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

let usbId = null;
try {
  const got = await eda.lib_Device.getByLcscIds('C129019');
  const d = Array.isArray(got) ? got[0] : got;
  const a = await eda.sch_SourcePrimitiveComponent.add({
    ...ctx, libraryUuid: d.symbol.libraryUuid, name: d.name,
    x: 880, y: 370, rotation: 0, mirror: false, designator: 'USB1'
  });
  if (a.ok) { usbId = a.value.primitiveId; out.added = usbId; } else out.fail.push('add:' + a.error.code);
} catch (e) { out.fail.push('addEXC'); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);

if (usbId) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: usbId });
  if (g.ok) {
    for (const p of g.value) {
      const nm = String(p.pinName || '');
      if (!NCNAMES.some(n => nm.toUpperCase().includes(n))) continue;
      try {
        const s = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: usbId, pinId: p.pinId, noConnect: true });
        if (s.ok) out.nc.push(nm); else out.fail.push('nc:' + nm + ':' + s.error.code);
      } catch (e) { out.fail.push('ncEXC:' + nm); }
    }
  } else out.fail.push('geo');
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
