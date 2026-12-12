const out = { ready: false };
try { out.wait = await eda.dmt_Project.waitForReady(); } catch (e) { out.waitErr = String(e); }
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 3000, r));
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  out.pages = (pages || []).map(p => ({ name: p.name, uuid: p.uuid }));
} catch (e) { out.pagesErr = e.code || String(e); }
try {
  const info = await eda.dmt_Project.getCurrentProjectInfo();
  out.project = info && info.data ? { uuid: info.uuid, pages: (info.data[0].schematic.page || []).map(p => ({ name: p.name, uuid: p.uuid })) } : null;
} catch (e) { out.projErr = e.code || String(e); }
return out;
