const out = {};
try {
  const arr = await eda.lib_Device.getByLcscIds(['C97876', 'C77390', 'C207048', 'C3895588', 'C2892570', 'C42380241']);
  out.byLcsc = (arr && (arr.value || arr) || []).map(d => ({ name: d.name, uuid: d.uuid, lcsc: d.supplierId || (d.properties || {}).SupplierPart }));
} catch (e) { out.err = String(e); }
return out;
