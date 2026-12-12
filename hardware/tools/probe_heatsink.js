const out = {};
for (const k of ['heatsink', 'HEATSINK', '散热', '散热器', 'Heatsink']) {
  try {
    const r = await eda.lib_Device.search(k);
    out[k] = (r && (r.value || r) || []).slice(0, 20).map(d => ({ name: d.name, uuid: d.uuid, lcsc: d.supplierId || (d.properties || {}).SupplierPart }));
  } catch (e) { out[k] = 'ERR:' + (e.code || String(e)); }
}
return out;
