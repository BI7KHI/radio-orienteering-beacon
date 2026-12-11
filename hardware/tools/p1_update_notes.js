const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const OLD = ['14888dd655c3fdf8', '37c44592dd513773', 'db3b430e04b29373'];
const NEW = [
  { x: 40, y: 128, text: 'PD3.0 sink CH224Q (C46061833, CFG1=24k -> request 12V) + buck-boost charger BQ25792 (C2862876, I2C 0x6B)' },
  { x: 40, y: 106, text: 'Charge path: USB-C J10 -> CH224Q -> BQ25792 VBUS(2/3) -> L1 1.5uH (SW1 28/SW2 26) -> BAT(22/23) -> R53 10mR -> BAT_B+' },
  { x: 40, y: 84, text: 'PROG R59=10.5k => POR default 3S/12.6V/1A (no firmware needed); SYS(25) not loaded; TS NTC 10k to REGN' },
];
const out = { removed: 0, added: [] };
for (const id of OLD) {
  try { const r = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: id }); if (r.ok) out.removed++; } catch (e) {}
}
for (const n of NEW) {
  try { const r = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: n.text, x: n.x, y: n.y }); out.added.push(r.ok ? 1 : r.error); } catch (e) { out.added.push('ERR'); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
