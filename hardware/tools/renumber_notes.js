// renumber the note titles to match the new page order (P1..P7)
const JOBS = [["P3_MCU", "93aa6dbdeb7bc417", 120, 262, "P3 MCU / UI / SENSING"], ["P5_PA_3V5", "5dbb06fb9beec996", 60, 780, "P5 3.5 MHz PA CHAIN (IRF510 C-class) + PA RAIL REGULATOR (TPS54331)"], ["P6_PA_144", "e0786452005a4a96", 60, 790, "P6  144 MHz PA + A2A AM MODULATOR"], ["P7_Antenna", "3143b6dd63ccba34", 90, 400, "P7 ANTENNA PORTS + VSWR DETECTOR"]];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = [];
for (const [page, oldId, x, y, newText] of JOBS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page };
  const r = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: oldId });
  if (!r.ok) { out.push(page + ':del:' + r.error.code); continue; }
  const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: newText, x, y, rotation: 0 });
  out.push(page + ':' + (a.ok ? 'ok' : a.error.code));
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
