const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = { move: {}, removed: [], added: [] };
for (const [id, x, y] of [
  ['191a8533047f9d05', 60, 560],   // C81
  ['b208d029570623f2', 380, 700],  // C79
  ['96182dcf8c3ad516', 480, 700],  // C80
  ['47dcfdf9df7871a2', 400, 760],  // R84
  ['cf7aeaf120844fc2', 540, 760]   // R85
]) out.move[id] = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: id, x, y });
// remove all labels in region (including stubs labels)
const lr = await eda.sch_Document.getElementsInRegion({ ...ctx, region: { minX: 40, minY: 540, maxX: 600, maxY: 820 }, types: ['NetLabel'] });
for (const e of (lr.value || [])) {
  const r = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: e.primitiveId || e.id });
  out.removed.push(r.ok);
}
// remove stubs (wires) in region that belong to new block? Keep wires; labels define net. Old stub wires with wrong net names may cause conflicts.
// Add direct labels at pins
const add = async (net, x, y, rot) => {
  const r = await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...ctx, net, x, y, rotation: rot || 0 });
  out.added.push({ net, x, y, r: r.ok ? r.value : r.error });
};
const PN = {
  1: 'EN_BB', 2: 'VCC_BB', 5: 'GND', 6: 'FSW_BB', 7: '+12V', 8: 'SW1_BB', 9: 'GND', 10: 'SW2_BB',
  11: 'VOUT_BB', 12: 'VOUT_BB', 13: '+PA35V', 14: 'FB_35', 15: 'COMP_35', 17: 'GND', 18: 'VCC_BB', 19: 'BT2_BB', 20: 'BT1_BB'
};
const UY = { 1: 740, 2: 730, 5: 700, 6: 690, 7: 680, 8: 670, 9: 660, 10: 650, 11: 640, 12: 645, 13: 655, 14: 665, 15: 675, 17: 695, 18: 705, 19: 715, 20: 725 };
for (const [p, net] of Object.entries(PN)) {
  const x = Number(p) <= 11 ? 100 : 240;
  await add(net, x, UY[p], Number(p) <= 11 ? 180 : 0);
}
const P = [
  ['SW1_BB', 280, 670], ['SW2_BB', 280, 710],
  ['GND', 60, 580], ['+12V', 60, 540],
  ['VOUT_BB', 310, 620], ['GND', 350, 620],
  ['VCC_BB', 385, 600], ['GND', 415, 600],
  ['BT1_BB', 360, 700], ['SW1_BB', 400, 700],
  ['BT2_BB', 460, 700], ['SW2_BB', 500, 700],
  ['FSW_BB', 260, 750], ['GND', 300, 750],
  ['+12V', 380, 760], ['EN_BB', 420, 760],
  ['EN_BB', 520, 760], ['GND', 560, 760],
  ['VOUT_BB', 330, 710], ['+PA35V', 330, 670],
  ['+PA35V', 110, 400], ['FB_35', 150, 400],
  ['GND', 150, 360], ['COMP_35', 200, 455],
  ['GND', 200, 380], ['GND', 230, 505], ['GND', 265, 505]
];
for (const [net, x, y] of P) await add(net, x, y, 0);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 2000, r));
return out;
