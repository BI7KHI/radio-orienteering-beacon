// netlist audit: list nets with pin counts, flag single-pin nets (likely broken by segmented wiring)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1500, r));

const raw = await eda.sch_Netlist.getNetlist('JLCEDA');
const net = JSON.parse(raw || '{}');
const out = { keyCount: Object.keys(net).length, sample: null, nets: [] };
out.sample = JSON.stringify(net).slice(0, 600);

// JLCEDA format: try common shapes
let netsObj = net.nets || net.net || null;
if (!netsObj) {
  // fallback: object of netName -> {pins:[...]} or array
  netsObj = {};
  for (const [k, v] of Object.entries(net)) if (Array.isArray(v) || (v && typeof v === 'object')) netsObj[k] = v;
}
const res = [];
for (const [name, v] of Object.entries(netsObj)) {
  let pins = [];
  if (Array.isArray(v)) pins = v;
  else if (v && Array.isArray(v.pins)) pins = v.pins;
  else if (v && Array.isArray(v.nodes)) pins = v.nodes;
  res.push({ name, count: pins.length });
}
res.sort((a, b) => a.count - b.count);
out.single = res.filter(r => r.count <= 1);
out.total = res.length;
out.nets = res.slice(0, 60);
return out;
