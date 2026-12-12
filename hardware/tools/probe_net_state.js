const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data && info.data[0];
const out = { uuid: info.uuid, dataLen: (info.data || []).length, pages: (b && b.schematic && b.schematic.page || []).map(p => p.name) };
for (const p of (out.pages || [])) {
  const pg = (b.schematic.page || []).find(x => x.name === p);
  const t = await eda.dmt_EditorControl.openDocument(pg.uuid).catch(e => 'ERR:' + e);
  const ready = await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
  out[p] = { open: t, ready };
}
const nl = await eda.sch_Netlist.getNetlist('JLCEDA').catch(e => 'ERR:' + e);
out.netLen = (nl || '').length;
try { out.compCount = Object.keys(JSON.parse(nl || '{}').components || {}).length; } catch (e) { out.compCount = 'parse err'; }
return out;
