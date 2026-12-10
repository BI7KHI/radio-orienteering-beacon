// detailed DRC items (warnings too) with page names and designators
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
for (const p of (b.schematic.page || [])) {
  await eda.dmt_EditorControl.openDocument(p.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(p.uuid, 20000).catch(() => false);
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('t', 1500, r));
const v = await eda.sch_Drc.check(true, false, true);
const arr = (Array.isArray(v) ? v : []).map(x => (typeof x === 'string' ? JSON.parse(x) : x));
const byPage = {};
for (const p of (b.schematic.page || [])) byPage[p.uuid] = p.name;
return arr.map(o => ({
  type: o.type, rule: o.rule,
  page: (o.primitives || []).map(pr => byPage[pr.sheet] || pr.sheet).join(','),
  ids: (o.primitives || []).map(pr => pr.primitiveId + '/' + pr.name).join(',')
}));
