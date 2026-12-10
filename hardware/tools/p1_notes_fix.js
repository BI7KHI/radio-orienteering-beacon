// targeted note rewrite on P1_BMS (keeps the human-added frame + title block untouched)
const REMOVE = ["a195839e4502f1f3", "0ff173cea22a3b8a", "e1287aeaf6abe7fd", "aab1792d88a1f24d", "f69c5f719de06af5", "96f95541cc838261", "14db7672abcae270"];
const LINES = ["P1 BMS / PD CHARGING / POWER SWITCH", "3S 18650 pack 9.0-12.6V; BMS BQ7791500PWR (C2876946): OVP 4.25V, UVP 2.80V, passive balancing 100R", "PD3.0 sink + buck-boost charger IP2368 (C5203723): negotiates 12V; accepts 5V/2A and boosts to 12.6V", "Charge path: USB-C J10 -> IP2368 (VBUS / CC1-CC2 / DP-DM) -> LX1-LX2 + 10uH -> BAT -> PACK+", "I2C (LED1/LED2 pins) to ESP32-C3 battery gauge; battery NTC on TS pin for temperature protection", "Power switch AO3407 (C727158) high side + SS12D00; gate 100k/100nF soft start", "OPEN: R40-R42 are continuous bleed, replace with CB-controlled balance FETs; verify IP2368 sense 10mohm"];
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P1_BMS' };
const out = { removed: 0, added: 0, fail: [] };
for (const id of REMOVE) {
  const r = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: id });
  if (r.ok) out.removed++; else out.fail.push(id + ':' + r.error.code);
}
let y = 300;
for (const t of LINES) {
  const r = await eda.sch_SourcePrimitiveText.add({ ...ctx, text: t, x: 90, y, rotation: 0 });
  if (r.ok) out.added++; else out.fail.push('add:' + r.error.code);
  y -= 22;
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 20000 }).catch(() => false);
return out;
