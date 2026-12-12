const out = {};
for (const k of ['4.7pF', '4R7', 'C20729559']) {
  try {
    const r = await eda.lib_Device.searchByProperties({ keyword: k }, undefined, undefined, undefined, 1, 10);
    out[k] = (r && (r.value || r) || []).map(d => ({ name: d.name, uuid: d.uuid }));
  } catch (e) { out[k] = 'ERR:' + (e.code || String(e)); }
}
return out;
