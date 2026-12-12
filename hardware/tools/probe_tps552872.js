const out = {};
try {
  const arr = await eda.lib_Device.getByLcscIds(['C22427496', 'C2864583', 'C2876595']);
  out.byLcsc = (arr && (arr.value || arr) || []).map(d => ({ name: d.name, uuid: d.uuid, libraryUuid: d.libraryUuid, lcsc: d.supplierId || (d.properties || {}).SupplierPart }));
} catch (e) { out.byLcsc = 'ERR:' + (e.code || String(e)); }
try {
  const r = await eda.lib_Device.searchByProperties({ keyword: 'TPS552872' }, undefined, undefined, undefined, 1, 5);
  out.search = (r && (r.value || r) || []).map(d => ({ name: d.name, uuid: d.uuid, libraryUuid: d.libraryUuid }));
} catch (e) { out.search = 'ERR:' + (e.code || String(e)); }
return out;
