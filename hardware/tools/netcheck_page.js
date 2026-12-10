// verify connectivity for one page after rewire
const PAGE = 'P6_Antenna';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === PAGE);
await eda.dmt_EditorControl.closeDocument(page.uuid).catch(() => {});
await new Promise(r => eda.sys_Timer.setTimeoutTimer('c', 1200, r));
await eda.dmt_EditorControl.openDocument(page.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(page.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 3500, r));
const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
const nets = {};
for (const [id, c] of Object.entries(net.components || {})) {
  const ref = (c.props || {}).Designator || id;
  if (!/^(J7|J8|D2|D3|D4|D5|R61|R62|C61|C62|U8|U9)$/.test(ref)) continue;
  for (const [pin, pi] of Object.entries(c.pinInfoMap || {})) {
    const n = (pi && pi.net) || '(none)';
    (nets[n] = nets[n] || []).push(ref + '.' + pin);
  }
}
return Object.entries(nets).map(([n, p]) => ({ net: n, count: p.length, pins: p }));
