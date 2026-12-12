const out = {};
const kws = ['0603WAF1102T5E', '0603WAF2202T5E', 'CL10B223KB8NNNC', 'TNR6045S-4R7MTF', 'HoLR1206-1W-50mR'];
for (const k of kws) {
  try {
    const r = await eda.lib_Device.searchByProperties({ keyword: k }, undefined, undefined, undefined, 1, 3);
    out[k] = (r && (r.value || r) || []).map(d => ({ name: d.name, uuid: d.uuid, libraryUuid: d.libraryUuid }));
  } catch (e) { out[k] = 'ERR:' + (e.code || String(e)); }
}
return out;
