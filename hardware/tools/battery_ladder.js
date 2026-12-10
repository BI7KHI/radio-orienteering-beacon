// battery ladder: move 8 parts onto 4 rails, drop their old stubs, draw rails + taps
const MOVES = [["5087dfa0ae131ae1", 180, 640, "C14663", "C40"], ["c8cbc7b6db172cec", 180, 680, "C14663", "C41"], ["1a40b120d39845c5", 180, 720, "C14663", "C42"], ["54efa70f7b106c4f", 360, 680, "C14663", "C43"], ["c29260d08e5e698e", 280, 640, "C4046643", "R40"], ["83f2bb0c89034a6c", 280, 680, "C4046643", "R41"], ["ab5c5a9923d91c83", 280, 720, "C4046643", "R42"], ["7036692a26c68314", 280, 580, "C700826", "RT2"]];
const OLD_PINS = ["079769a59b6f95c3", "0aebca1967909127", "0c00bd5d21f6a76b", "3e8803742b64e40b", "44b26a93c1864f8e", "619399d34d24e9dd", "75c158cbb79cfea2", "7687f481dfe24736", "7965f7ad01e172c2", "8371a9e30da9148b", "903c5d67a5469607", "93f850fb05b3b2ac", "bdb759b418e8c881", "de98e4c592361647", "dffc16d84971dcad", "fa0abc5080a5046e"];
const WIRES = [{"net": "BAT_B-", "line": [[105, 620], [180, 620]]}, {"net": "BAT_B-", "line": [[180, 620], [280, 620]]}, {"net": "BAT_B-", "line": [[280, 620], [330, 620]]}, {"net": "CELL1_P", "line": [[105, 660], [180, 660]]}, {"net": "CELL1_P", "line": [[180, 660], [280, 660]]}, {"net": "CELL1_P", "line": [[280, 660], [330, 660]]}, {"net": "CELL2_P", "line": [[105, 700], [180, 700]]}, {"net": "CELL2_P", "line": [[180, 700], [280, 700]]}, {"net": "CELL2_P", "line": [[280, 700], [330, 700]]}, {"net": "BAT_B+", "line": [[105, 740], [180, 740]]}, {"net": "BAT_B+", "line": [[180, 740], [280, 740]]}, {"net": "BAT_B+", "line": [[280, 740], [330, 740]]}, {"net": "BAT_B+", "line": [[100, 715], [126, 715], [126, 740]]}, {"net": "CELL2_P", "line": [[100, 705], [119, 705], [119, 700]]}, {"net": "CELL1_P", "line": [[100, 695], [112, 695], [112, 660]]}, {"net": "BAT_B-", "line": [[100, 685], [105, 685], [105, 620]]}, {"net": "BAT_B-", "line": [[360, 660], [360, 620], [330, 620]]}, {"net": "BAT_B+", "line": [[360, 700], [360, 740], [330, 740]]}];
const STUBS = [{"net": "BAT_B-", "line": [[330, 620], [350, 620]]}, {"net": "CELL1_P", "line": [[330, 660], [350, 660]]}, {"net": "CELL2_P", "line": [[330, 700], [350, 700]]}, {"net": "BAT_B+", "line": [[330, 740], [350, 740]]}, {"net": "NTC_TS", "line": [[280, 560], [260, 560]]}];
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { moved: 0, dropped: 0, wires: 0, stubs: 0, fail: [] };

for (const [id, x, y, lcsc, ref] of MOVES) {
  const u = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: id, x, y });
  if (!u.ok) { out.fail.push(ref + ':move:' + u.error.code); continue; }
  let d = null;
  try { const got = await eda.lib_Device.getByLcscIds(lcsc); d = Array.isArray(got) ? got[0] : got; } catch (e) {}
  if (d) {
    await eda.sch_SourcePrimitiveComponent.replace({ ...ctx, primitiveId: id, libraryUuid: d.symbol.libraryUuid, name: d.name });
  }
  out.moved++;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

for (const gid of OLD_PINS) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: gid });
  if (r.ok) out.dropped++; else out.fail.push('drop:' + r.error.code);
}
for (const w of WIRES) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: w.line, net: w.net });
  if (r.ok) out.wires++; else out.fail.push('wire:' + w.net + ':' + r.error.code);
}
for (const s of STUBS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: s.line, net: s.net });
  if (r.ok) out.stubs++; else out.fail.push('stub:' + s.net + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
