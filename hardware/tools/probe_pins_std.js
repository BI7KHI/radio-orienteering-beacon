// dump pin numbers + names + nets for selected designators
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 30000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 3000, r));
const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
const want = ['D2','Q1','Q11','D9','D3','D1','F1','U5','U6','Q8','Q2','D4','D5','D7','U8','U9','U10','U11','U13'];
const out = {};
for (const [id, c] of Object.entries(net.components || {})) {
  const ref = (c.props || {}).Designator;
  if (!want.includes(ref)) continue;
  out[ref] = Object.entries(c.pinInfoMap || {}).map(([pin, pi]) => ({ pin, name: pi.pinName, net: pi.net }));
}
return out;
