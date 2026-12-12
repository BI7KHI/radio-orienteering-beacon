const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P5_PA_3V5');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P5_PA_3V5' };
const out = { rm: [], add: [] };
const old = ['d81d7160549b35d1', '7a0831137dfafec0', '089a67e666442acd', '05fb05432ef112a7'];
for (const id of old) {
  const r = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: id });
  out.rm.push(r.ok);
}
const add = async (x, y, text) => {
  const r = await eda.sch_SourcePrimitiveText.add({ ...ctx, x, y, text });
  out.add.push(r.ok ? r.value : r.error);
};
await add(15, 110, 'TPS552872: Vout = 1.2 x (1 + 100k/11k) = 12.11 V -> +PA35V; RSNS 50mOhm (1A); FSW 47k (~425 kHz); EN 100k/22k; COMP 22k+22nF; VCC 4.7uF');
await add(15, 140, 'P5 3.5 MHz PA CHAIN (IRF510 C-class) + PA RAIL REGULATOR (TPS552872 Buck-Boost)');
await add(15, 65, 'PA power control: GPIO21 (P3 pad 31) -> PWM_35 -> R77 10k + C73 1uF LPF (fc~16 Hz) -> D9 1N4148W');
await add(15, 35, '-> R79 22k -> FB_35 injection: Vout = 12.11 V (PWM 0%) ... ~6.7 V (100%) => PA 1.2-4.1 W');
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1200, r));
return out;
