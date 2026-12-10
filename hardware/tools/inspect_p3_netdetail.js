// Dump P3 detailed net info: components, pin nets, wires, labels, net flags
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pages = b.schematic.page || [];
const p3 = pages.find(p => (p.name || '').includes('P3'));
if (!p3) return { error: 'no P3', pages: pages.map(p => p.name) };
await eda.dmt_EditorControl.openDocument(p3.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(p3.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1500, r));

const out = { page: p3.name, uuid: p3.uuid };
const comps = await eda.sch_SourcePrimitiveComponent.getAll();
out.comps = (comps || []).map(c => ({ id: c.id, ref: c.designator || c.name, x: c.x, y: c.y, part: (c.part && (c.part.name || c.part.title)) || '' }));
const wires = await eda.sch_SourcePrimitiveWire.getAll();
out.wires = (wires || []).map(w => ({ id: w.id, net: w.net, line: w.line, name: w.name || '' }));
try {
  const flags = await eda.sch_SourcePrimitiveNetFlag.getAll();
  out.flags = (flags || []).map(f => ({ id: f.id, net: f.net, type: f.type, x: f.x, y: f.y }));
} catch (e) { out.flags = 'ERR ' + (e.code || e); }
try {
  const labels = await eda.sch_SourcePrimitiveNetLabel.getAll();
  out.labels = (labels || []).map(l => ({ id: l.id, net: l.net, x: l.x, y: l.y, text: l.text }));
} catch (e) { out.labels = 'ERR ' + (e.code || e); }
return out;
