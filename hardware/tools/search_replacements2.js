const KEYS = ['ESP32-C3-MINI-1', '22uH 6x6', 'SWPA6045', 'SWPA6050', 'EC11', 'OLED 0.96 I2C', 'SSD1306'];
const out = {};
for (const k of KEYS) {
  try {
    const r = await eda.lib_Device.search(k, undefined, undefined, undefined, 8, 1);
    out[k] = (r || []).map(d => ({
      n: d.name,
      sp: (d.otherProperty || {})['Supplier Part'] || d.supplierId || '',
      fp: (d.otherProperty || {})['Supplier Footprint'] || '',
      mpn: (d.otherProperty || {})['Manufacturer Part'] || '',
    }));
  } catch (e) { out[k] = 'ERR:' + (e.code || String(e).slice(0, 40)); }
}
return out;
