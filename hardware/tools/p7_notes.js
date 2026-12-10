// add the notes block to the BMS page
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P7_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 800, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P7_BMS' };
const lines = ["P7 BMS / PD CHARGING / POWER SWITCH", "3S 18650 pack 9.0-12.6V; BMS BQ7791500PWR (C2876946): OVP 4.25V, UVP 2.80V, passive balancing 100R", "PD sink CH224K (C970725) requests 20V; charger CN3767 (C81968) 1.5A CC/CV to 12.6V", "Power switch AO3407 (C727158) high side + SS12D00, gate RC 100k/100nF soft start", "Battery J9 XH2.54-4P = B- / B1 / B2 / B+; output J11 -> +12V (P1)", "Charge path: USB-C J10 -> CH224K (20V) -> CN3767 -> PACK+", "OPEN: verify BQ77915 threshold variant of C2876946 before ordering"];
let y = 300;
const made = [];
for (const t of lines) {
  const r = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: t, x: 90, y, rotation: 0 });
  if (r.ok) made.push(r.value.primitiveId);
  y -= 22;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return { added: made.length };
