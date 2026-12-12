const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { wires: [], labels: [], rm: [] };
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p5 = await ctxOf('P5_PA_3V5');
const W5 = async (line, net) => out.wires.push(await eda.sch_SourcePrimitiveWire.add({ ...p5, line, net }));
const L5 = async (net, x, y, rot) => out.labels.push(await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p5, net, x, y, rotation: rot || 0 }));
// C13: bottom pin to LPF3 node, top pin to GND
await W5([[595, 285], [595, 300]], 'LPF3');
await W5([[595, 300], [620, 300]], 'LPF3');
await W5([[595, 255], [595, 240]], 'GND');
await L5('GND', 595, 240, 180);
// C28: bottom pin to LPF1 node, top pin to GND
await W5([[460, 285], [460, 300]], 'LPF1');
await W5([[460, 300], [485, 300]], 'LPF1');
await W5([[460, 255], [460, 240]], 'GND');
await L5('GND', 460, 240, 180);
const p3 = await ctxOf('P3_MCU');
const w = await eda.sch_SourcePrimitiveWire.add({ ...p3, line: [[810, 730], [780, 730]], net: 'KEY_PA_MCU' });
const l = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...p3, net: 'KEY_PA_MCU', x: 780, y: 730, rotation: 180 });
out.wires.push(w); out.labels.push(l);
// remove dangling wire if present
out.rm.push(await eda.sch_SourcePrimitiveWire.remove({ ...p3, primitiveId: '0812fd11b04a076f' }).catch ? null : await eda.sch_SourcePrimitiveWire.remove({ ...p3, primitiveId: '0812fd11b04a076f' }));
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
