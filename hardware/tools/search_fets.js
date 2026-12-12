const KEYS = ['AO3402', 'AO3406', 'DMN3051L', 'DMN3063L', 'FDN337N', 'NTR4003N', 'SI2308', 'SSM3K339R'];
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
