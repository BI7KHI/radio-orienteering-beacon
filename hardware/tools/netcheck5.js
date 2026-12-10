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
const keys = Object.keys(comps);
const first = comps[keys[0]];
// a component with a real part (designator not starting with #)
let sample = null;
for (const k of keys) {
  const d = comps[k].props || comps[k];
  if (d.Designator && !String(d.Designator).startsWith('#')) { sample = { id: k, obj: comps[k] }; break; }
}
return {
  count: keys.length,
  componentKeys: Object.keys(first || {}),
  propKeys: Object.keys((first && first.props) || {}).slice(0, 40),
  sample: JSON.stringify(sample).slice(0, 1200)
};
