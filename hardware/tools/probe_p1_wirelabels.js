const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 4000, maxY: 4000 }, types: ['Wire', 'NetLabel'] });
const els = rr.value || [];
const targets = ['726de484a20d5534', 'a63110d3e1d05c28'];
const out = { wires: [], onWire: [] };
function segHit(l, x, y) {
  for (let i = 1; i < l.length; i++) {
    const [x1, y1] = l[i - 1], [x2, y2] = l[i];
    if (Math.abs(x1 - x2) < 0.01) {
      if (Math.abs(x - x1) < 0.01 && y >= Math.min(y1, y2) - 0.01 && y <= Math.max(y1, y2) + 0.01) return true;
    } else if (Math.abs(y1 - y2) < 0.01) {
      if (Math.abs(y - y1) < 0.01 && x >= Math.min(x1, x2) - 0.01 && x <= Math.max(x1, x2) + 0.01) return true;
    }
  }
  return false;
}
for (const t of targets) {
  const w = els.find(e => e.type === 'Wire' && e.primitiveId === t);
  if (!w) { out.wires.push({ id: t, missing: true }); continue; }
  out.wires.push({ id: t, net: w.net, line: w.line });
  for (const e of els) {
    if (e.type === 'NetLabel' && segHit(w.line || [], e.x, e.y)) {
      out.onWire.push({ id: e.primitiveId, net: e.net, x: e.x, y: e.y, on: t });
    }
  }
}
// also print all labels on page whose net != own? (dup labels at same coords)
const groups = {};
for (const e of els) if (e.type === 'NetLabel') {
  const k = Math.round(e.x * 10) + ',' + Math.round(e.y * 10);
  (groups[k] = groups[k] || []).push({ id: e.primitiveId, net: e.net });
}
out.dupLabels = Object.values(groups).filter(g => g.length > 1);
return out;
