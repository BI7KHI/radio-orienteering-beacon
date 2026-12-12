// Replace D9 (1N4148WS, C126329) with 1N4148W SOD-123 (C2892570, in stock) — same function
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = {};
// find D9
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -200, minY: -200, maxX: 1200, maxY: 1000 }, types: ['Component'] });
const d9 = (rr.value || []).find(e => e.designator === 'D9');
if (!d9) return { err: 'D9 not found' };
out.oldId = d9.primitiveId;
let dev = null;
try { dev = await eda.lib_Device.getByLcscIds('C2892570'); } catch (e) { out.lookup = e.code; }
if (!dev) return { err: 'device C2892570', out };
try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: d9.primitiveId }); out.del = r.ok ? 1 : r.error; } catch (e) { out.del = e.code; }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
try {
  const a = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: dev.libraryUuid, name: dev.name, x: 630, y: 470, designator: 'D9', rotation: 0, mirror: false });
  out.add = a.ok ? a.value.primitiveId : a.error;
} catch (e) { out.add = e.code; }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
if (out.add) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: out.add });
  if (g.ok) {
    out.pins = [];
    for (const p of g.value) {
      const nm = (p.pinName || '').toUpperCase();
      let net = null;
      if (nm.indexOf('A') >= 0) net = 'RC_FILT';
      else if (nm.indexOf('K') >= 0) net = 'INJ_C';
      else net = (p.pinNumber === '1') ? 'INJ_C' : 'RC_FILT';
      const dx = (p.x >= 630) ? 15 : -15;
      try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.pins.push({ num: p.pinNumber, name: p.pinName, net, ok: w.ok ? 1 : w.error }); } catch (e) { out.pins.push({ num: p.pinNumber, err: e.code }); }
    }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
