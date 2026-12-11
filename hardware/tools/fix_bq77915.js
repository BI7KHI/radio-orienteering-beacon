// Fix BQ77915 support circuits: VDD RC, AVDD cap, VTB/TS pull-up, PRES pull-up, LD RLD, OCDP ROCD,
// SRP/SRN swap, LPWR floating, PACK_NEG -> GND, and re-stub GND pins that were in shared groups.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1000, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const U10 = '18439730cf71d3c8';
const R46 = '55851a0d74079c4c';
const Q10 = '2a884b9441359afb';
const out = { removed: [], added: [], nc: [] };

// 1) disconnect the pins we are re-routing (per-pin wire removal)
const detail = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: U10 });
const pinIdOf = (d, num) => { const p = (d.pins || []).find(x => x.pinNumber === num); return p ? p.pinId : null; };
const DISC = { [U10]: ['1', '2', '10', '11', '14', '15', '17', '19', '22'], [R46]: ['2'], [Q10]: ['2'] };
for (const [id, nums] of Object.entries(DISC)) {
  const d = (id === U10) ? detail : await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
  for (const num of nums) {
    const pid = pinIdOf(d, num);
    if (!pid) { out.removed.push({ id, num, err: 'no pinId' }); continue; }
    try { const r = await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: id, pinId: pid }); out.removed.push({ id, num, removed: r.ok ? r.value.removedWires : r.error }); }
    catch (e) { out.removed.push({ id, num, err: e.code || String(e) }); }
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);

// 2) add the six support parts
const ADDS = [
  { ref: 'R70', lcsc: 'C21190', x: 270, y: 700 },   // 1k RVDD
  { ref: 'C72', lcsc: 'C15849', x: 310, y: 700 },   // 1uF CVDD
  { ref: 'C71', lcsc: 'C15849', x: 350, y: 700 },   // 1uF AVDD
  { ref: 'R67', lcsc: 'C25804', x: 270, y: 740 },   // 10k RHIB
  { ref: 'R68', lcsc: 'C114622', x: 310, y: 740 },  // 470k RLD
  { ref: 'R69', lcsc: 'C25803', x: 350, y: 740 },   // 100k ROCD
];
const NETS = {
  R70: { '1': 'BAT_B+', '2': 'VDD_C' },
  C72: { '1': 'VDD_C', '2': 'GND' },
  C71: { '1': 'AVDD_C', '2': 'GND' },
  R67: { '1': 'BAT_B+', '2': 'PRES_C' },
  R68: { '1': 'LD_C', '2': 'GND' },
  R69: { '1': 'OCDP_C', '2': 'GND' },
};
const ids = {};
for (const a of ADDS) {
  let dev = null;
  try { dev = await eda.lib_Device.getByLcscIds(a.lcsc); } catch (e) {}
  if (!dev) { out.added.push({ ref: a.ref, err: 'device' }); continue; }
  try {
    const r = await eda.sch_SourcePrimitiveComponent.add({ ...ctx, libraryUuid: dev.libraryUuid, name: dev.name, x: a.x, y: a.y, designator: a.ref, rotation: 0, mirror: false });
    if (r.ok) ids[a.ref] = r.value.primitiveId;
    out.added.push({ ref: a.ref, ok: r.ok ? 1 : r.error });
  } catch (e) { out.added.push({ ref: a.ref, err: e.code }); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
for (const a of ADDS) {
  const id = ids[a.ref]; if (!id) continue;
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  if (!g.ok) continue;
  for (const p of g.value) {
    const net = (NETS[a.ref] || {})[p.pinNumber]; if (!net) continue;
    const dx = (p.x === a.x) ? 15 : (p.x > a.x ? 15 : -15);
    try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net }); out.added.push({ ref: a.ref, pin: p.pinNumber, net, ok: w.ok ? 1 : w.error }); } catch (e) {}
  }
}

// 3) U10 / R46 / Q10 pin stubs
const STUBS = [
  { id: U10, num: '1', net: 'VDD_C' },
  { id: U10, num: '2', net: 'AVDD_C' },
  { id: U10, num: '10', net: 'BAT_B-' },
  { id: U10, num: '11', net: 'SENSE' },
  { id: U10, num: '14', net: 'LD_C' },
  { id: U10, num: '16', net: 'GND' },
  { id: U10, num: '17', net: 'OCDP_C' },
  { id: U10, num: '19', net: 'VTB_C' },
  { id: U10, num: '20', net: 'GND' },
  { id: U10, num: '22', net: 'PRES_C' },
  { id: U10, num: '23', net: 'GND' },
  { id: U10, num: '24', net: 'GND' },
  { id: R46, num: '2', net: 'VTB_C' },
  { id: Q10, num: '2', net: 'GND' },
];
const dmap = { [U10]: detail };
for (const s of STUBS) {
  let d = dmap[s.id];
  if (!d) { d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: s.id }); dmap[s.id] = d; }
  const p = (d.pins || []).find(x => x.pinNumber === s.num);
  if (!p) { out.added.push({ id: s.id, num: s.num, err: 'no pin' }); continue; }
  const dx = (p.x >= d.x) ? 15 : -15;
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + dx, p.y]], net: s.net }); out.added.push({ id: s.id, num: s.num, net: s.net, ok: w.ok ? 1 : w.error }); } catch (e) { out.added.push({ id: s.id, num: s.num, err: e.code }); }
}
// 4) LPWR floating -> No-Connect
const lw = (detail.pins || []).find(x => x.pinNumber === '15');
if (lw) { try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: U10, pinId: lw.pinId, noConnect: true }); out.nc.push({ pin: '15', ok: r.ok ? 1 : r.error }); } catch (e) { out.nc.push({ pin: '15', err: e.code }); } }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
