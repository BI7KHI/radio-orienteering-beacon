// wait until project tree ready (skill: poll data[0].pcb.uuid)
let ok = false, last = null;
for (let i = 0; i < 60; i++) {
  const info = await eda.dmt_Project.getCurrentProjectInfo();
  last = info;
  if (info && info.data && info.data[0] && info.data[0].pcb && info.data[0].pcb.uuid) { ok = true; break; }
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w' + i, 500, r));
}
return { ok, pages: (last && last.data && last.data[0] && last.data[0].schematic && last.data[0].schematic.page || []).map(p => p.name), uuid: last && last.data && last.data[0] && last.data[0].pcb && last.data[0].pcb.uuid };
