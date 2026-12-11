const KEYS = ['IRF510PBF', 'S9013', 'SWPA6045S220MT', 'SWPA6045S1R0MT', 'ESP32-C3-MINI-1-N4X', '0.96OLED', 'EC1106S'];
const out = {};
for (const k of KEYS) {
  try {
    const r = await eda.lib_Device.search(k, undefined, undefined, undefined, 6, 1);
    out[k] = (r || []).map(d => ({
      n: d.name,
      sp: (d.otherProperty || {})['Supplier Part'] || d.supplierId || '',
      fp: (d.otherProperty || {})['Supplier Footprint'] || '',
      mpn: (d.otherProperty || {})['Manufacturer Part'] || '',
    }));
  } catch (e) { out[k] = 'ERR:' + (e.code || String(e).slice(0, 40)); }
}
return out;
