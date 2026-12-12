const out = {};
try {
  const arr = await eda.lib_Device.getByLcscIds(['C7466756', 'C4693', 'C116600']);
  out.devs = (arr && (arr.value || arr) || []).map(d => ({ name: d.name, uuid: d.uuid, libraryUuid: d.libraryUuid, footprint: d.footprint, symbol: d.symbol }));
} catch (e) { out.err = String(e); }
return out;
