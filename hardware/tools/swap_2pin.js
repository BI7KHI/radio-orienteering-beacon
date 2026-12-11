// Swap 2-pin parts by delete + re-add at same anchor + reconnect new pins to old wire endpoints.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ITEMS = [
  { page: 'P3_MCU', ref: 'RT1', old: '456dec060aec4b8c', lcsc: 'C20612968', nets: { '1': 'GND', '2': 'NTC_SENSE' } },
  { page: 'P1_BMS', ref: 'RT2', old: '7036692a26c68314', lcsc: 'C20612968', nets: { '1': 'GND', '2': 'NTC_TS' } },
  { page: 'P2_Power', ref: 'F1', old: '76cf770ba8213b01', lcsc: 'C720185', nets: { '1': '+12V_IN', '2': 'FUSED_12V' } },
];
const out = [];
function lroute(a, c) {
  const [x1, y1] = a, [x2, y2] = c;
  if (x1 === x2 || y1 === y2) return [[x1, y1], [x2, y2]];
  return [[x1, y1], [x1, y2], [x2, y2]];
}
for (const it of ITEMS) {
  const pg = (b.schematic.page || []).find(p => p.name === it.page);
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: it.page };
  const rec = { ref: it.ref };
  try {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: it.old });
    rec.anchor = d.ok ? { x: d.value.x, y: d.value.y, rotation: d.value.rotation, mirror: d.value.mirror } : d.error;
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: it.old });
    rec.oldPins = g.ok ? g.value.map(p => ({ num: p.pinNumber, x: p.x, y: p.y })) : g.error;
  } catch (e) { rec.err = e.code || String(e); out.push(rec); continue; }
  if (!rec.anchor || !rec.oldPins) { out.push(rec); continue; }
  // remove
  try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: it.old }); rec.remove = r.ok ? 1 : r.error; } catch (e) { rec.remove = 'ERR'; }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  // lookup device + add
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(it.lcsc); } catch (e) { rec.err = 'lookup'; out.push(rec); continue; }
  rec.dev = dev && dev.name;
  let newId = null;
  try {
    const r = await eda.sch_SourcePrimitiveComponent.add({
      ...ctx, libraryUuid: dev.libraryUuid, name: dev.name,
      x: rec.anchor.x, y: rec.anchor.y, designator: it.ref,
      rotation: rec.anchor.rotation || 0, mirror: !!rec.anchor.mirror,
    });
    rec.add = r.ok ? r.value : r.error;
    newId = r.ok ? r.value.primitiveId : null;
  } catch (e) { rec.add = 'ERR ' + (e.code || String(e)); }
  if (!newId) { out.push(rec); continue; }
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  // reconnect
  rec.wires = [];
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: newId });
    if (g.ok) {
      for (const p of g.value) {
        const old = rec.oldPins.find(o => o.num === p.pinNumber);
        const net = it.nets[p.pinNumber];
        if (!old || !net) { rec.wires.push({ num: p.pinNumber, skip: 'no mapping' }); continue; }
        if (Math.abs(old.x - p.x) < 1e-6 && Math.abs(old.y - p.y) < 1e-6) { rec.wires.push({ num: p.pinNumber, net, same: 1 }); continue; }
        const line = lroute([p.x, p.y], [old.x, old.y]);
        try {
          const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line, net });
          rec.wires.push({ num: p.pinNumber, net, ok: r.ok ? 1 : r.error });
        } catch (e) { rec.wires.push({ num: p.pinNumber, net, err: e.code }); }
      }
    }
  } catch (e) { rec.wires.push('ERR ' + (e.code || String(e))); }
  out.push(rec);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
