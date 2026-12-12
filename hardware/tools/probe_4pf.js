const out = {};
try {
  const arr = await eda.lib_Device.getByLcscIds(['C3905285', 'C3895588']);
  out.byLcsc = (arr && (arr.value || arr) || []).map(d => ({ name: d.name, uuid: d.uuid }));
} catch (e) { out.err = String(e); }
return out;
