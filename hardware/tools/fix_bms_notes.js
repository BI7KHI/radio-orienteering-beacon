// renumber the note titles to match the new page order (P1..P7)
const JOBS = [["P1_BMS", "fba39f586050debe", 90, 168, "OPEN: internal passive balancing via VC pins (CBI->GND enables, CBO floats); R40-R42=100R sense, C7/C8/C48=0.1uF filter"], ["P1_BMS", "1e965eac471e33be", 90, 278, "3S 18650 pack 9.0-12.6V; BMS BQ7791500PWR: OVP 4.25V, UVP 2.80V, balance start 3.8V, I_bal ~10mA"]];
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
