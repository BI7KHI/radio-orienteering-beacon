// rail label reduction test: only the middle segment of each battery rail keeps the net name
const DELETE = ["b3933d5bbc00ba74", "9a7b27ad7f7e78ce", "d27a835a7528918a", "00c69468fa45bcc9", "c1dd8f5665be3c74", "71b178b256ad4df0", "37e21231b9c12fb6", "099e49a284853ca7", "4169165aaf60be52", "c011831dff6be315", "d05297f859f3c27c", "b03493829adc6daa"];
const ADDS = [{"line": [[105, 620], [180, 620]]}, {"line": [[180, 620], [280, 620]], "net": "BAT_B-"}, {"line": [[280, 620], [330, 620]]}, {"line": [[105, 660], [180, 660]]}, {"line": [[180, 660], [280, 660]], "net": "CELL1_P"}, {"line": [[280, 660], [330, 660]]}, {"line": [[105, 700], [180, 700]]}, {"line": [[180, 700], [280, 700]], "net": "CELL2_P"}, {"line": [[280, 700], [330, 700]]}, {"line": [[105, 740], [180, 740]]}, {"line": [[180, 740], [280, 740]], "net": "BAT_B+"}, {"line": [[280, 740], [330, 740]]}];
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, fail: [] };
for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + r.error.code);
}
for (const a of ADDS) {
  const opt = { ...ctx, line: a.line };
  if (a.net) opt.net = a.net;
  const r = await eda.sch_SourcePrimitiveWire.add(opt);
  if (r.ok) out.added++; else out.fail.push('add:' + (a.net || 'unnamed') + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
