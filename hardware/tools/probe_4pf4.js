const out = {};
try {
  const arr = await eda.lib_Device.getByLcscIds(['C161179', 'C57140', 'C3905285', 'C3895588', 'C97876', 'C77390']);
  out.byLcsc = (arr && (arr.value || arr) || []).map(d => ({ name: d.name, uuid: d.uuid }));
} catch (e) { out.err = String(e); }
return out;
