// SW3 定点修复：拆 2-3 短接、上拉改接源极、C46 挪开、SW3.3 设 NC
const PAGE = 'P1_BMS';
const DELETE = [["+3V3", 685], ["+3V3", 675], ["USER_KEY", 665], ["TONE_1K", 655], ["VBATT_SENSE", 645], ["ADC_VSWR_FWD", 635], ["ADC_VSWR_REV", 625], ["NTC_SENSE", 615], ["I2C_SDA", 605], ["I2C_SCL", 595], ["BUZZ_DRV", 585], ["ENC_B", 575], ["BOOT_KEY", 565], ["ENC_A", 555], ["ENC_SW", 545], ["USB_DM", 535], ["USB_DP", 525]];
const ADDS = [{"net": "+3V3", "line": [[175, 685], [155, 685]]}, {"net": "+3V3", "line": [[175, 675], [155, 675]]}, {"net": "USER_KEY", "line": [[175, 665], [155, 665]]}, {"net": "TONE_1K", "line": [[175, 655], [155, 655]]}, {"net": "VBATT_SENSE", "line": [[175, 645], [155, 645]]}, {"net": "ADC_VSWR_FWD", "line": [[175, 635], [155, 635]]}, {"net": "ADC_VSWR_REV", "line": [[175, 625], [155, 625]]}, {"net": "NTC_SENSE", "line": [[175, 615], [155, 615]]}, {"net": "I2C_SDA", "line": [[175, 605], [155, 605]]}, {"net": "I2C_SCL", "line": [[175, 595], [155, 595]]}, {"net": "BUZZ_DRV", "line": [[175, 585], [155, 585]]}, {"net": "ENC_B", "line": [[175, 575], [155, 575]]}, {"net": "BOOT_KEY", "line": [[175, 565], [155, 565]]}, {"net": "ENC_A", "line": [[175, 555], [155, 555]]}, {"net": "ENC_SW", "line": [[175, 545], [155, 545]]}, {"net": "USB_DM", "line": [[175, 535], [155, 535]]}, {"net": "USB_DP", "line": [[175, 525], [155, 525]]}, {"net": "GND", "line": [[200, 475], [200, 455]]}, {"net": "GND", "line": [[210, 475], [210, 455]]}, {"net": "GND", "line": [[220, 475], [220, 455]]}, {"net": "GND", "line": [[230, 475], [230, 455]]}, {"net": "GND", "line": [[240, 475], [240, 455]]}, {"net": "GND", "line": [[250, 475], [250, 455]]}, {"net": "GND", "line": [[260, 475], [260, 455]]}, {"net": "GND", "line": [[270, 475], [270, 455]]}, {"net": "GND", "line": [[280, 475], [280, 455]]}, {"net": "GND", "line": [[290, 475], [290, 455]]}, {"net": "GND", "line": [[300, 475], [300, 455]]}, {"net": "GND", "line": [[310, 475], [310, 455]]}, {"net": "GND", "line": [[320, 475], [320, 455]]}, {"net": "GND", "line": [[330, 475], [330, 455]]}, {"net": "GND", "line": [[340, 475], [340, 455]]}, {"net": "GND", "line": [[350, 475], [350, 455]]}, {"net": "GND", "line": [[360, 475], [360, 455]]}, {"net": "GND", "line": [[370, 475], [370, 455]]}, {"net": "GND", "line": [[380, 475], [380, 455]]}, {"net": "GND", "line": [[390, 475], [390, 455]]}, {"net": "GND", "line": [[400, 475], [400, 455]]}, {"net": "GND", "line": [[410, 475], [410, 455]]}];
const MOVE = ["none", 0, 0, "C14663"];      // [compId, x, y, lcsc]
const NC = ["55869ece719212f5", 0];          // [compId, pinNumber]
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const out = { removed: 0, added: 0, fail: [] };

for (const id of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push('rm:' + id.slice(0, 8) + ':' + r.error.code);
}

// move C46 clear of the switch
const [cid, cx, cy, clcsc] = MOVE;
const u = await eda.sch_SourcePrimitiveComponent.update({ ...ctx, primitiveId: cid, x: cx, y: cy });
out.moved = u.ok ? 1 : u.error.code;
try {
  const got = await eda.lib_Device.getByLcscIds(clcsc);
  const d = Array.isArray(got) ? got[0] : got;
  if (d) {
    const r = await eda.sch_SourcePrimitiveComponent.replace({
      ...ctx, primitiveId: cid, libraryUuid: d.symbol.libraryUuid, name: d.name
    });
    out.rebound = r.ok;
  }
} catch (e) { out.rebound = 'EXC'; }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);

for (const a of ADDS) {
  const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: a.line, net: a.net });
  if (r.ok) out.added++; else out.fail.push('add:' + a.net + ':' + r.error.code);
}

// SW3.3 -> No-Connect
try {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: NC[0] });
  if (g.ok) {
    const p = g.value.find(x => String(x.pinNumber) === String(NC[1]));
    if (p) {
      const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: NC[0], pinId: p.pinId, noConnect: true });
      out.nc = r.ok ? 1 : (r.error && r.error.code);
    } else out.nc = 'pin-not-found';
  } else out.nc = 'geo-fail';
} catch (e) { out.nc = 'EXC'; }

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
