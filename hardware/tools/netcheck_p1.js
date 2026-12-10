// compact connectivity report for P1_Power only
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P1_Power');
await eda.dmt_EditorControl.closeDocument(page.uuid).catch(() => {});
await new Promise(r => eda.sys_Timer.setTimeoutTimer('c', 1200, r));
await eda.dmt_EditorControl.openDocument(page.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(page.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('r', 2500, r));
const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
const comps = net.components || {};
const rows = [];
for (const [id, c] of Object.entries(comps)) {
  const ref = (c.props || {}).Designator || id;
  if (!/^(J1|F1|D1|Q1|C1|C2|U1|L1|C3|U2|C4|C5|R1|R2|C6)$/.test(ref)) continue;
  const pins = c.pinInfoMap || {};
  rows.push(ref + ': ' + Object.entries(pins).map(([pn, pi]) => pn + '=' + ((pi && pi.net) || '?')).join(' '));
}
return rows;
