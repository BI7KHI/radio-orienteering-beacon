// final connectivity report -> JSON (net, pin count, pins)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.closeDocument(p.uuid).catch(() => {});
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('c', 1200, r));
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('r', 3000, r));
const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
const nets = {};
for (const [id, c] of Object.entries(net.components || {})) {
  const ref = (c.props || {}).Designator || id;
  for (const [pin, pi] of Object.entries(c.pinInfoMap || {})) {
    const n = (pi && pi.net) || '(none)';
    (nets[n] = nets[n] || []).push(ref + '.' + pin);
  }
}
const rows = Object.entries(nets).map(([name, pins]) => ({ name, count: pins.length, pins })).sort((a, b) => b.count - a.count);
return rows;
