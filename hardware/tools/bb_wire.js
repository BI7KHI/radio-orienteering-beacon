const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = { labels: [], nc: [], moves: {} };
// move C80 away from C79
out.moves.C80 = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: '96182dcf8c3ad516', x: 460, y: 630 });
const addLabel = async (net, x, y, rot) => {
  const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x, y, rotation: rot || 0 });
  out.labels.push({ net, x, y, r: r.ok ? r.value : r.error });
};
// U21 pin map
const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: '7cd2d3911db62f9a' });
const pins = d.ok ? d.value.pins : [];
const PN = {
  '1': 'EN_BB', '2': 'VCC_BB', '3': null, '4': null, '5': 'GND', '6': 'FSW_BB', '7': '+12V', '8': 'SW1_BB',
  '9': 'GND', '10': 'SW2_BB', '11': 'VOUT_BB', '12': 'VOUT_BB', '13': '+PA35V', '14': 'FB_35', '15': 'COMP_35',
  '16': null, '17': 'GND', '18': 'VCC_BB', '19': 'BT2_BB', '20': 'BT1_BB', '21': null
};
for (const p of pins) {
  const net = PN[p.pinNumber];
  if (!net) {
    out.nc.push({ pin: p.pinNumber, r: await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: '7cd2d3911db62f9a', pinId: p.pinId, noConnect: true }) });
    continue;
  }
  const rot = p.x < 170 ? 180 : 0;
  await addLabel(net, p.x, p.y, rot);
}
// passives: [net, x, y, rot]
const pass = [
  ['SW1_BB', 280, 670, 0], ['SW2_BB', 280, 710, 0],
  ['+12V', 80, 640, 0], ['GND', 80, 600, 0],
  ['VOUT_BB', 310, 620, 0], ['GND', 350, 620, 180],
  ['VCC_BB', 385, 600, 0], ['GND', 415, 600, 180],
  ['BT1_BB', 380, 630, 0], ['SW1_BB', 420, 630, 180],
  ['BT2_BB', 440, 630, 0], ['SW2_BB', 480, 630, 180],
  ['FSW_BB', 260, 750, 0], ['GND', 300, 750, 180],
  ['+12V', 400, 750, 0], ['EN_BB', 440, 750, 180],
  ['EN_BB', 460, 750, 0], ['GND', 500, 750, 180],
  ['VOUT_BB', 330, 710, 0], ['+PA35V', 330, 670, 180],
  ['+PA35V', 110, 400, 180], ['FB_35', 150, 400, 0],
  ['FB_35', 150, 400, 0], ['GND', 150, 360, 180],
  ['COMP_35', 200, 455, 0], ['GND', 200, 380, 180]
];
for (const [net, x, y, rot] of pass) await addLabel(net, x, y, rot);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
return out;
