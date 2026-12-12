const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1100, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 4000, maxY: 4000 }, types: ['Wire', 'NetLabel', 'Component'] });
const els = rr.value || [];
const ids = ['726de484a20d5534', 'a63110d3e1d05c28'];
const out = { wires: [], near: [], labels: [] };
const wires = els.filter(e => e.type === 'Wire' && ids.includes(e.primitiveId));
out.wires = wires.map(w => ({ id: w.primitiveId, net: w.net, n: (w.line || []).length }));
const labels = els.filter(e => e.type === 'NetLabel');
out.labels = labels.map(l => ({ id: l.primitiveId, net: l.net, x: l.x, y: l.y }));
// for each label, min distance to any vertex and to any segment of the two wires
function distPointSeg(px, py, x1, y1, x2, y2) {
  const dx = x2 - x1, dy = y2 - y1;
  const l2 = dx * dx + dy * dy;
  if (l2 === 0) return Math.hypot(px - x1, py - y1);
  let t = ((px - x1) * dx + (py - y1) * dy) / l2;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (x1 + t * dx), py - (y1 + t * dy));
}
for (const w of wires) {
  const l = w.line || [];
  for (const lb of labels) {
    let best = 1e9, bestSeg = null;
    for (let i = 1; i < l.length; i++) {
      const d = distPointSeg(lb.x, lb.y, l[i - 1][0], l[i - 1][1], l[i][0], l[i][1]);
      if (d < best) { best = d; bestSeg = [l[i - 1], l[i]]; }
    }
    if (best < 3.0) out.near.push({ label: lb, dist: +best.toFixed(2), wire: w.primitiveId, net: w.net, seg: bestSeg });
  }
}
return out;
