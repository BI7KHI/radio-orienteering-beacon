// targeted splits: NTC_TS off CHARGE_OUT, R46 pull-up, I2C stubs on IP2368
const DELETE = ["196a1f018d9bd1a8", "2680fa986001ad74", "3eb73f2b6b686b0c", "5051b3d75329f674", "6c1bc11eabbbd411", "76674a8437292f9e", "7f6080724a5799ac", "e8f8f434e3eac7e9"];
const ADDS = [{"net": "NTC_TS", "line": [[475, 715], [495, 715]]}, {"net": "NTC_TS", "line": [[540, 715], [520, 715]]}, {"net": "NTC_TS", "line": [[900, 500], [920, 500]]}, {"net": "NTC_TS", "line": [[800, 420], [820, 420]]}, {"net": "CHARGE_OUT", "line": [[800, 310], [820, 310]]}, {"net": "CHARGE_OUT", "line": [[800, 320], [820, 320]]}, {"net": "CHARGE_OUT", "line": [[900, 340], [920, 340]]}, {"net": "CHARGE_OUT", "line": [[860, 500], [880, 500]]}, {"net": "CHARGE_OUT", "line": [[960, 440], [980, 440]]}, {"net": "BAT_B+", "line": [[900, 540], [920, 540]]}, {"net": "GND", "line": [[860, 540], [880, 540]]}, {"net": "I2C_SDA", "line": [[800, 470], [820, 470]]}, {"net": "I2C_SCL", "line": [[800, 480], [820, 480]]}];
const PAGE = 'P1_BMS';
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, fail: [] };
for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id.slice(0, 8) + ':' + r.error.code);
}
for (const a of ADDS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: a.line, net: a.net });
  if (r.ok) out.added++; else out.fail.push('add:' + a.net + ':' + r.error.code);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
