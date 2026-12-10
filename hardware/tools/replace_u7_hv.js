// Replace U7 (TLV9061, 5.5V max, wrongly on +12V) with TLV9301IDBVR (40V, SOT-23-5, LCSC C2867945)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => (p.name || '').includes('P6'));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const LOG = '0819f05c4eef4c71ace90d822a990e87';
const OLD = 'db543de204f8dabb';
const log = {};

// 1) remove old U7
try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: OLD }); log.remove = r.ok ? r.value : r.error; }
catch (e) { log.remove = 'ERR ' + (e.code || String(e)); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

// 2) add TLV9301 at the same anchor
let newId = null;
try {
  const r = await eda.sch_SourcePrimitiveComponent.add({
    ...ctx, libraryUuid: LOG, name: 'TLV9301IDBVR', x: 100, y: 260,
    designator: 'U7', rotation: 0, mirror: false,
  });
  log.add = r.ok ? r.value : r.error;
  newId = r.ok ? (r.value.primitiveId || r.value.id) : null;
} catch (e) { log.add = 'ERR ' + (e.code || String(e)); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

// 3) read new pin geometry and wire each functional pin to its old net endpoint
const TARGET = {
  'OUT': [135, 250, 'MOD_DRV'],
  'IN-': [135, 260, 'MOD_FB'],
  'V-': [135, 270, 'GND'],
  'IN+': [65, 270, 'TONE_1K'],
  'V+': [65, 250, '+12V'],
};
log.pins = null;
log.wires = [];
if (newId) {
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: newId });
    if (g.ok) {
      log.pins = g.value.map((p, i) => ({ i: i + 1, n: p.pinName, num: p.pinNumber, x: p.x, y: p.y }));
      for (const p of g.value) {
        const t = TARGET[p.pinName];
        if (!t) continue;
        const line = [[p.x, p.y], [t[0], t[1]]];
        try {
          const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line, net: t[2] });
          log.wires.push({ net: t[2], from: [p.x, p.y], to: [t[0], t[1]], ok: r.ok ? r.value : r.error });
        } catch (e) { log.wires.push({ net: t[2], err: e.code || String(e) }); }
      }
    } else log.pins = g.error;
  } catch (e) { log.pins = 'ERR ' + (e.code || String(e)); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 40000 }).catch(() => false);
return log;
