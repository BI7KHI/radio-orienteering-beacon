// renumber the note titles to match the new page order (P1..P7)
const JOBS = [["P2_Power", "0c7bd8b3b0138c30", 450, 806, "P2 POWER & PROTECTION"], ["P4_Synth", "fca0ed16276c17f2", 860, 800, "P4 FREQUENCY SYNTHESIS & TIMEBASE"]];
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
