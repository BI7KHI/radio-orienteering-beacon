// netlist check with the documented close+reopen barrier (netlist is stale right after writes)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pages = b.schematic.page || [];
// 1) close every page
for (const p of pages) {
  try { await eda.dmt_EditorControl.closeDocument(p.uuid); } catch (e) {}
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('c', 1500, r));
// 2) reopen every page
for (const p of pages) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('r', 3000, r));

const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
const comps = net.components || {};
const nets = {};
for (const [id, c] of Object.entries(comps)) {
  const ref = (c.props || {}).Designator || id;
  for (const [pin, pi] of Object.entries(c.pinInfoMap || {})) {
    const n = (pi && pi.net) || '(none)';
    (nets[n] = nets[n] || []).push(ref + '.' + pin);
  }
}
const rows = Object.entries(nets).map(([name, pins]) => ({ name, count: pins.length, pins })).sort((a, b) => a.count - b.count);
const interesting = ['+12V', '+5V', '+3V3', 'GND'];
return {
  netCount: rows.length,
  singleCount: rows.filter(r => r.count <= 1).length,
  single: rows.filter(r => r.count <= 1).slice(0, 15),
  key: rows.filter(r => interesting.includes(r.name)).map(r => ({ name: r.name, count: r.count })),
  d1: (comps && Object.values(comps).find(c => (c.props || {}).Designator === 'D1') || {}).pinInfoMap
};
