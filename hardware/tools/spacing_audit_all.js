// Spacing / accidental-connection audit for ALL pages (dynamic names)
// - coincident pins of different components (could be same-net normal junction)
// - pin pairs of different components within 10 units
// - wire endpoints of different nets within 5 units
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pages = (b.schematic.page || []).map(p => p.name);
const D = 10;
const out = {};
for (const name of pages) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 700, r));
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
  const rr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: -500, minY: -500, maxX: 4000, maxY: 4000 }, types: ['Component', 'Wire'] });
  const comps = (rr.value || []).filter(e => e.type === 'Component');
  const wires = (rr.value || []).filter(e => e.type === 'Wire');
  const allPins = [];
  for (const c of comps) {
    try {
      const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: c.primitiveId });
      if (!g.ok) continue;
      for (const p of g.value) allPins.push({ ref: c.designator, num: p.pinNumber, x: p.x, y: p.y });
    } catch (e) {}
  }
  const coincident = [], near = [];
  for (let i = 0; i < allPins.length; i++) {
    for (let j = i + 1; j < allPins.length; j++) {
      const A = allPins[i], B = allPins[j];
      if (A.ref === B.ref) continue;
      const d = Math.hypot(A.x - B.x, A.y - B.y);
      if (d < 0.01) coincident.push({ a: A.ref + '.' + A.num, b: B.ref + '.' + B.num, x: A.x, y: A.y });
      else if (d < D) near.push({ a: A.ref + '.' + A.num, b: B.ref + '.' + B.num, d: +d.toFixed(1) });
    }
  }
  const ends = [];
  for (const w of wires) {
    const l = w.line || [];
    if (!l.length) continue;
    ends.push({ net: w.net, x: l[0][0], y: l[0][1], id: w.primitiveId });
    ends.push({ net: w.net, x: l[l.length - 1][0], y: l[l.length - 1][1], id: w.primitiveId });
  }
  const nearEnds = [];
  for (let i = 0; i < ends.length; i++) {
    for (let j = i + 1; j < ends.length; j++) {
      const A = ends[i], B = ends[j];
      if (A.id === B.id || A.net === B.net) continue;
      const d = Math.hypot(A.x - B.x, A.y - B.y);
      if (d > 0.01 && d < 5) nearEnds.push({ netA: A.net, netB: B.net, d: +d.toFixed(1), x: A.x, y: A.y });
    }
  }
  out[name] = { pins: allPins.length, coincident: coincident.slice(0, 40), near: near.sort((a, b) => a.d - b.d).slice(0, 30), nearEnds: nearEnds.slice(0, 30) };
}
return out;
