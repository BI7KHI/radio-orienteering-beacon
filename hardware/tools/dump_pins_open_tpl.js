// Dump every component's pins with open documents (canvas coords), including pin numbers.
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ITEMS = %ITEMS%;
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
const out = [];
for (const it of ITEMS) {
  const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: it.page };
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: it.id });
    if (g.ok) out.push({ page: it.page, ref: it.ref, id: it.id, pins: g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y, side: p.side, pinId: p.pinId })) });
  } catch (e) {}
}
return out;
