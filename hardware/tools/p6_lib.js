const out = {};
try {
  const arr = await eda.lib_Device.getByLcscIds(['C113998', 'C601102', 'C22427496']);
  out.byLcsc = (arr && (arr.value || arr) || []).map(d => ({ name: d.name, uuid: d.uuid, libraryUuid: d.libraryUuid }));
} catch (e) { out.err = String(e); }
return out;
