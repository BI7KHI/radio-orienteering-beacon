const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1200, r));
const raw = (await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}';
const net = JSON.parse(raw);
const keys = Object.keys(net);
const out = { keys, len: raw.length };
for (const k of keys) {
  const v = net[k];
  out[k] = Array.isArray(v) ? 'array[' + v.length + ']' : typeof v;
}
// try the most likely container
for (const cand of ['netlist', 'nets', 'netList', 'netData']) {
  const v = net[cand];
  if (Array.isArray(v) && v.length) { out.netSample = JSON.stringify(v.slice(0, 3)); break; }
  if (v && typeof v === 'object') { out.netSample = JSON.stringify(Object.entries(v).slice(0, 3)); break; }
}
return out;
