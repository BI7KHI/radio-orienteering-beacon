// P6_Antenna: fix stale page title text P7 -> P6
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 900, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P6_Antenna' };
const out = [];
try { await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: 'f2fd030a5294ff6e' }); out.push('rm'); } catch (e) { out.push(e.code); }
try { const a = await eda.sch_SourcePrimitiveText.add({ ...ctx, x: 20, y: 310, text: 'P6 ANTENNA PORTS + VSWR DETECTOR' }); out.push(a.ok ? 'add' : a.error); } catch (e) { out.push(e.code); }
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
