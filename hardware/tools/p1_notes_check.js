// Update P1 page notes to reflect datasheet-corrected values/nets
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P1_BMS');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 1200, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const REPL = [
  { oldId: '8170b8b26b8a43a9', x: 40, y: 150, text: '3S 18650 pack 9.0-12.6V; BMS BQ7791500PWR: OVP 4.20V/200mV, UVP 2.90V/400mV, balance start 3.8V, I_bal~50mA' },
  { oldId: '422a011bb4d27255', x: 40, y: 106, text: 'Charge path: USB-C J10 -> CH224Q -> BQ25792 VBUS(2/3) -> L1 1uH (SW1 28/SW2 26) -> BAT(22/23) -> BAT_B+ (R53 removed; BATP 100R)' },
  { oldId: '8bb40e802aefc146', x: 40, y: 84, text: 'PROG R59=10.5k -> 1.5MHz/3S(12.6V/1A); ILIM R55 47k/R56 100k -> 3.4V -> IIN 3A; TS: RT2+R57(10k REGN)' },
  { oldId: '447b58d8a774b9ea', x: 40, y: 40, text: 'BQ77915: R40-42=33R/C7,C8,C48=1uF; R46=10k(TS_BMS)+RT3 B3435; RSNS R43=10mR; R80/R81+C75/C76 SRP/SRN filter' },
];
const out = [];
for (const r of REPL) {
  try { await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: r.oldId }); } catch (e) {}
  try { const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: r.x, y: r.y, text: r.text }); out.push(a.ok ? 1 : a.error); } catch (e) { out.push(e.code); }
}
// add one more note line about TS split
try { const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: 40, y: 62, text: 'TS split: BQ25792 uses RT2 (B3435) + R57 10k to REGN; BQ77915 uses RT3 (B3435) + R46 10k to VTB' }); out.push(a.ok ? 1 : a.error); } catch (e) { out.push(e.code); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
