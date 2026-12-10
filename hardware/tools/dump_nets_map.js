// dump every component's pin -> net mapping (from the current netlist)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 3000, r));
const net = JSON.parse((await eda.sch_Netlist.getNetlist('JLCEDA')) || '{}');
const out = [];
for (const [id, c] of Object.entries(net.components || {})) {
  const props = c.props || {};
  out.push({ ref: props.Designator || id, lcsc: props['Supplier Part'] || '', pins: c.pinInfoMap || {} });
}
return out;
