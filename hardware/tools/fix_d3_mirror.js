// Fix D3 B5819W orientation: VBUS -> +5V (cathode to +5V, anode to VBUS)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const out = {};
try {
  const r = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: '5a64926f6bc7ceed', mirror: true });
  out.update = r.ok ? r.value : r.error;
} catch (e) { out.update = 'ERR ' + (e.code || String(e)); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: '5a64926f6bc7ceed' });
out.pins = g.ok ? g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y })) : g.error;
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
