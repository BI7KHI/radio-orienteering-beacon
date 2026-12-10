// inspect netlist shape and pin counts per net
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1500, r));
const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
const out = { types: {}, netsShape: [], compCount: Object.keys(net.components || {}).length };
const nets = net.nets || [];
out.netCount = nets.length;
if (nets.length) out.firstNet = JSON.stringify(nets[0]).slice(0, 400);
const rows = nets.map(n => {
  const name = n.name || n.net || n.id || '?';
  const pins = n.pins || n.nodes || n.components || [];
  return { name, count: Array.isArray(pins) ? pins.length : -1, keys: Object.keys(n).join(',') };
});
rows.sort((a, b) => a.count - b.count);
out.single = rows.filter(r => r.count <= 1).slice(0, 40);
out.weak = rows.filter(r => r.count >= 2 && r.count <= 2).slice(0, 10);
out.total = rows.length;
return out;
