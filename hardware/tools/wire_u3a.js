// targeted wire delete/add on an explicit page (no template page-name guessing)
const PAGE = "P3_MCU";
const DELETE = ["cfb0c22ffb9511cb"];
const ADDS = [{"net": "+3V3", "line": [[175, 685], [155, 685]]}, {"net": "+3V3", "line": [[175, 675], [155, 675]]}, {"net": "USER_KEY", "line": [[175, 665], [155, 665]]}, {"net": "TONE_1K", "line": [[175, 655], [155, 655]]}, {"net": "VBATT_SENSE", "line": [[175, 645], [155, 645]]}, {"net": "ADC_VSWR_FWD", "line": [[175, 635], [155, 635]]}, {"net": "ADC_VSWR_REV", "line": [[175, 625], [155, 625]]}, {"net": "NTC_SENSE", "line": [[175, 615], [155, 615]]}, {"net": "I2C_SDA", "line": [[175, 605], [155, 605]]}, {"net": "I2C_SCL", "line": [[175, 595], [155, 595]]}, {"net": "BUZZ_DRV", "line": [[175, 585], [155, 585]]}, {"net": "ENC_B", "line": [[175, 575], [155, 575]]}, {"net": "BOOT_KEY", "line": [[175, 565], [155, 565]]}, {"net": "ENC_A", "line": [[175, 555], [155, 555]]}, {"net": "ENC_SW", "line": [[175, 545], [155, 545]]}, {"net": "USB_DM", "line": [[175, 535], [155, 535]]}, {"net": "USB_DP", "line": [[175, 525], [155, 525]]}, {"net": "GND", "line": [[200, 475], [200, 455]]}, {"net": "GND", "line": [[210, 475], [210, 455]]}, {"net": "GND", "line": [[220, 475], [220, 455]]}, {"net": "GND", "line": [[230, 475], [230, 455]]}, {"net": "GND", "line": [[240, 475], [240, 455]]}, {"net": "GND", "line": [[250, 475], [250, 455]]}, {"net": "GND", "line": [[260, 475], [260, 455]]}, {"net": "GND", "line": [[270, 475], [270, 455]]}, {"net": "GND", "line": [[280, 475], [280, 455]]}, {"net": "GND", "line": [[290, 475], [290, 455]]}, {"net": "GND", "line": [[300, 475], [300, 455]]}, {"net": "GND", "line": [[310, 475], [310, 455]]}, {"net": "GND", "line": [[320, 475], [320, 455]]}, {"net": "GND", "line": [[330, 475], [330, 455]]}, {"net": "GND", "line": [[340, 475], [340, 455]]}, {"net": "GND", "line": [[350, 475], [350, 455]]}, {"net": "GND", "line": [[360, 475], [360, 455]]}, {"net": "GND", "line": [[370, 475], [370, 455]]}, {"net": "GND", "line": [[380, 475], [380, 455]]}, {"net": "GND", "line": [[390, 475], [390, 455]]}, {"net": "GND", "line": [[400, 475], [400, 455]]}, {"net": "GND", "line": [[410, 475], [410, 455]]}];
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
