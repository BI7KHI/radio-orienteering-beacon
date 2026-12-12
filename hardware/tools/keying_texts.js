const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = {};
async function ctxOf(pageName) {
  const pg = (b.schematic.page || []).find(p => p.name === pageName);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName };
}
const p5 = await ctxOf('P5_PA_3V5');
out.rmP5 = await eda.sch_SourcePrimitiveText.remove({ ...p5, primitiveId: '7d410216a78f6ba2' });
out.addP5 = await eda.sch_SourcePrimitiveText.add({
  ...p5, x: 15, y: 50,
  text: 'Keying Q2 AO3407A high-side: Q14 S9013 level shift (MCU GPIO20 = KEY_PA_MCU -> R25 10k -> KEY_PA -> R82 4.7k pulldown); R5 10k pull-up to +PA35V, C27 150nF gate-source (tau=1.5ms); key ON = GPIO20 high. UCC27517 0/12V via R16 10R.'
});
const p3 = await ctxOf('P3_MCU');
out.rmP3 = await eda.sch_SourcePrimitiveText.remove({ ...p3, primitiveId: 'de1cd0fa085760d8' });
out.addP3 = await eda.sch_SourcePrimitiveText.add({
  ...p3, x: 30, y: 30,
  text: 'BOOT=GPIO9; GPIO20(RXD0)=PA key output (KEY_PA_MCU); USER key removed; unused IO marked NC'
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
return out;
