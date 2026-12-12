const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const W = (line, net) => eda.sch_SourcePrimitiveWire.add({ ...ctx, line, net });
const L = (net, x, y) => eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x, y });
const out = { wires: [], labels: [] };
// Q2
out.wires.push(await W([[370, 430], [370, 450]], '+PA35V'));
out.labels.push(await L('+PA35V', 370, 450));
out.wires.push(await W([[370, 390], [370, 360]], 'PA_FEED'));
out.wires.push(await W([[390, 410], [410, 410]], 'GATE_KEY'));
out.labels.push(await L('GATE_KEY', 410, 410));
// Q14
out.wires.push(await W([[390, 510], [370, 510]], 'KEY_PA'));
out.labels.push(await L('KEY_PA', 370, 510));
out.wires.push(await W([[410, 490], [410, 470]], 'GND'));
out.labels.push(await L('GND', 410, 470));
out.wires.push(await W([[410, 530], [430, 530]], 'GATE_KEY'));
out.labels.push(await L('GATE_KEY', 430, 530));
// R82
out.wires.push(await W([[450, 510], [430, 510]], 'KEY_PA'));
out.labels.push(await L('KEY_PA', 430, 510));
out.wires.push(await W([[490, 510], [510, 510]], 'GND'));
out.labels.push(await L('GND', 510, 510));
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
return out;
