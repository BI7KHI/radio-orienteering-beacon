// fuzzy search the library for selection candidates
const KEYS = ["EC11 \u7f16\u7801\u5668", "\u6709\u6e90\u8702\u9e23\u5668 3V \u8d34\u7247", "S8050", "SSD1306 OLED 0.96"];
const out = {};
for (const k of KEYS) {
  try {
    const r = await eda.lib_Device.search(k, undefined, undefined, undefined, 5, 1);
    out[k] = (r || []).map(d => ({
      name: d.name,
      sp: (d.otherProperty || {})['Supplier Part'] || d.supplierId || '',
      fp: (d.otherProperty || {})['Supplier Footprint'] || ''
    }));
  } catch (e) {
    out[k] = 'ERR:' + (e.code || String(e).slice(0, 60));
  }
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 120, r));
}
return out;
