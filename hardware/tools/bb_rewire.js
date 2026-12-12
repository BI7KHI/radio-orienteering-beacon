const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = { removed: [], added: [] };
// 1) remove all net labels in the new block region
const lr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 50, minY: 560, maxX: 520, maxY: 820 }, types: ['NetLabel'] });
for (const e of (lr.value || [])) {
  const r = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: e.primitiveId || e.id });
  out.removed.push({ id: e.primitiveId || e.id, r: r.ok });
}
// 2) also remove stray labels at C20/C25 area and old COMP/FB labels if duplicated? keep old (outside region) because they may be valid.
// 3) gather components and pins
const cr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 0, minY: 100, maxX: 800, maxY: 820 }, types: ['Component'] });
const comp = {};
for (const e of (cr.value || [])) comp[e.designator] = e.primitiveId;
const geom = {};
for (const ref of Object.keys(comp)) {
  if (!['U21','L13','C81','C77','C78','C79','C80','R83','R84','R85','R86','R14','R15','R6','C24','C20','C25'].includes(ref)) continue;
  const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: comp[ref] });
  if (!d.ok) continue;
  geom[ref] = { cx: d.value.x, cy: d.value.y, pins: d.value.pins || [] };
}
const stub = async (ref, pinNumber, net) => {
  const g = geom[ref];
  if (!g) return;
  const p = g.pins.find(q => q.pinNumber === pinNumber);
  if (!p) return;
  const dx = p.x - g.cx, dy = p.y - g.cy;
  let ex = p.x, ey = p.y;
  if (Math.abs(dx) >= Math.abs(dy)) ex = p.x + (dx >= 0 ? 15 : -15);
  else ey = p.y + (dy >= 0 ? 15 : -15);
  const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [ex, ey]], net });
  const rot = ex < p.x ? 180 : 0;
  const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x: ex, y: ey, rotation: rot });
  out.added.push({ ref, pin: pinNumber, net, ex, ey, w: w.ok, l: l.ok ? l.value : l.error });
};
const U = {
  '1': 'EN_BB', '2': 'VCC_BB', '5': 'GND', '6': 'FSW_BB', '7': '+12V', '8': 'SW1_BB', '9': 'GND', '10': 'SW2_BB',
  '11': 'VOUT_BB', '12': 'VOUT_BB', '13': '+PA35V', '14': 'FB_35', '15': 'COMP_35', '17': 'GND', '18': 'VCC_BB',
  '19': 'BT2_BB', '20': 'BT1_BB'
};
for (const [p, n] of Object.entries(U)) await stub('U21', p, n);
const P = [
  ['L13', '1', 'SW1_BB'], ['L13', '2', 'SW2_BB'],
  ['C81', '1', 'GND'], ['C81', '2', '+12V'],
  ['C77', '1', 'VOUT_BB'], ['C77', '2', 'GND'],
  ['C78', '1', 'VCC_BB'], ['C78', '2', 'GND'],
  ['C79', '1', 'BT1_BB'], ['C79', '2', 'SW1_BB'],
  ['C80', '1', 'BT2_BB'], ['C80', '2', 'SW2_BB'],
  ['R83', '1', 'FSW_BB'], ['R83', '2', 'GND'],
  ['R84', '1', '+12V'], ['R84', '2', 'EN_BB'],
  ['R85', '1', 'EN_BB'], ['R85', '2', 'GND'],
  ['R86', '1', '+PA35V'], ['R86', '2', 'VOUT_BB'],
  ['R14', '1', 'FB_35'], ['R14', '2', '+PA35V'],
  ['R15', '1', 'GND'], ['R15', '2', 'FB_35'],
  ['R6', '2', 'COMP_35'], ['C24', '1', 'GND'],
  ['C20', '1', 'GND'], ['C25', '1', 'GND']
];
for (const [r, p, n] of P) await stub(r, p, n);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
return out;
