const out = {};
try {
  const arr = await eda.lib_Device.getByLcscIds(['C20729559']);
  out.byLcsc = (arr && (arr.value || arr) || []).map(d => ({ name: d.name, uuid: d.uuid }));
} catch (e) { out.err = String(e); }
return out;
