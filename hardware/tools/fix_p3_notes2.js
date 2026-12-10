// Update outdated P3 page notes (remove+add at same anchors) and add MCP4725 address note
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const page = (b.schematic.page || []).find(p => p.name === 'P3_MCU');
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: page.name };
const OLD = ['c0547d1c93e3cfa6', 'd554a46faea4de87', 'f88dca2e204e8f27'];
const NEW = [
  { x: 30, y: 96, text: 'Vbatt R21 100k / R22 30k -> 2.91 V @12.6 V (ADC 11 dB 0-3.1 V)' },
  { x: 30, y: 74, text: 'NTC 10k B3950 + 10k pull-up -> IO3 (ADC1_CH3), battery temperature' },
  { x: 30, y: 52, text: 'USB: Type-C 16P (USB1) + 22R -> IO19(D+)/IO18(D-); I2C SCL=IO5 SDA=IO4' },
  { x: 30, y: 118, text: 'MCP4725 A0=+3V3 -> I2C 0x61 (Si5351A=0x60, OLED=0x3C)' },
];
const out = { removed: 0, added: [] };
for (const id of OLD) {
  try { const r = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: id }); if (r.ok) out.removed++; } catch (e) {}
}
for (const n of NEW) {
  try { const r = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: n.text, x: n.x, y: n.y }); out.added.push(r.ok ? 1 : r.error); } catch (e) { out.added.push('ERR ' + e.code); }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
