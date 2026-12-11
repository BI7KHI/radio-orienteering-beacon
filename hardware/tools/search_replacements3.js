const KEYS = ['SWPA6045S1R0', '1uH 6x6', 'NTC 10k 0603', 'PTC 1210', 'TPS54331DR', 'SSD1306 4P', 'EC11 编码器'];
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
