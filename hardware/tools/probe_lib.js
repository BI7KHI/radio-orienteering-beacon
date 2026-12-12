const out = {};
try {
  const arr = await eda.lib_Device.getByLcscIds(['C239009', 'C25804', 'C727158']);
  out.byLcsc = (arr && (arr.value || arr) || []).map(d => ({ name: d.name, uuid: d.uuid, libraryUuid: d.libraryUuid, lcsc: d.supplierId || (d.properties || {}).SupplierPart }));
} catch (e) { out.getByLcsc = 'ERR:' + (e.code || String(e)); }
try {
  const r = await eda.lib_Device.searchByProperties({ supplierId: 'C239009' }, undefined, undefined, undefined, 1, 5);
  out.search = (r && (r.value || r) || []).map(d => ({ name: d.name, uuid: d.uuid, libraryUuid: d.libraryUuid }));
} catch (e) { out.search = 'ERR:' + (e.code || String(e)); }
return out;
