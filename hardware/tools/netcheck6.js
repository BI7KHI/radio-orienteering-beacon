// connectivity report from the netlist pinInfoMap: net -> pins, flag thin nets
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1200, r));
const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
const comps = net.components || {};
const sampleKeys = [];
let sample = null;
const nets = {};
let nPins = 0;
for (const [id, c] of Object.entries(comps)) {
  const props = c.props || {};
  const ref = props.Designator || id;
  const map = c.pinInfoMap || {};
  if (!sample && Object.keys(map).length) sample = { ref, map: JSON.stringify(map).slice(0, 500) };
  for (const [pin, info2] of Object.entries(map)) {
    const netName = (info2 && (info2.net || info2.netName || info2.name)) || '(no-net)';
    (nets[netName] = nets[netName] || []).push(ref + '.' + pin);
    nPins++;
  }
}
const rows = Object.entries(nets).map(([name, pins]) => ({ name, count: pins.length, pins })).sort((a, b) => a.count - b.count);
return {
  sample, pinCount: nPins, netCount: rows.length,
  single: rows.filter(r => r.count <= 1).slice(0, 25),
  biggest: rows.slice(-8).map(r => ({ name: r.name, count: r.count }))
};
