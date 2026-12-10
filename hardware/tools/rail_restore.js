// rail label reduction test: only the middle segment of each battery rail keeps the net name
const DELETE = ["11840b58d34aa0f4", "385705f63fc47999", "3a4ab558f5650a23", "7ef2007225f5051f", "98000e3f7b786b38", "9fe0db8d97a41977", "a1ce3f6b0430496f", "ab262dc7be5b1bee", "bb86ad341cd45e3b", "bc8c1576dd0b5b3c", "bd3252b2b591abca", "f21a3b06b7476e12"];
const ADDS = [{"line": [[105, 620], [180, 620]], "net": "BAT_B-"}, {"line": [[180, 620], [280, 620]], "net": "BAT_B-"}, {"line": [[280, 620], [330, 620]], "net": "BAT_B-"}, {"line": [[105, 660], [180, 660]], "net": "CELL1_P"}, {"line": [[180, 660], [280, 660]], "net": "CELL1_P"}, {"line": [[280, 660], [330, 660]], "net": "CELL1_P"}, {"line": [[105, 700], [180, 700]], "net": "CELL2_P"}, {"line": [[180, 700], [280, 700]], "net": "CELL2_P"}, {"line": [[280, 700], [330, 700]], "net": "CELL2_P"}, {"line": [[105, 740], [180, 740]], "net": "BAT_B+"}, {"line": [[180, 740], [280, 740]], "net": "BAT_B+"}, {"line": [[280, 740], [330, 740]], "net": "BAT_B+"}];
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
