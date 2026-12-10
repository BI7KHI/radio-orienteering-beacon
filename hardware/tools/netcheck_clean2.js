// clean-session netlist with project-tree polling
let info = null, b = null;
for (let i = 0; i < 30; i++) {
  info = await eda.dmt_Project.getCurrentProjectInfo().catch(() => null);
  b = info && info.data && info.data[0];
  if (b && b.schematic && b.schematic.page && b.schematic.page.length) break;
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('p' + i, 800, r));
}
if (!b || !b.schematic) return { err: 'project tree not ready', info: info && info.uuid };
for (const p of b.schematic.page) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 4000, r));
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
const rows = Object.entries(nets).map(([name, pins]) => ({ name, count: pins.length, pins })).sort((a, b) => b.count - a.count);
const pick = ['D1', 'F1', 'Q1', 'U1', 'L1', 'R1', 'R2', 'C6', 'Q3', 'Q4', 'J5'];
const perComp = {};
for (const c of Object.values(comps)) {
  const ref = (c.props || {}).Designator;
  if (pick.includes(ref)) perComp[ref] = Object.fromEntries(Object.entries(c.pinInfoMap || {}).map(([k, v]) => [k, (v && v.net) || null]));
}
return { pages: b.schematic.page.map(p => p.name), netCount: rows.length, single: rows.filter(r => r.count <= 1).length, top: rows.slice(0, 10).map(r => r.name + ':' + r.count), perComp };
