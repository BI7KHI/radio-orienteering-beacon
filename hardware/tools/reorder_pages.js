// move P7_BMS to the first position
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const schUuid = b.schematic.uuid;
await eda.dmt_Project.waitForReady().catch(() => false);
const all = await eda.dmt_Schematic.getAllSchematicPagesInfo();
const mine = all.filter(p => p.parentSchematicUuid === schUuid);
const before = mine.map(p => p.name);
const bms = mine.find(p => p.name === 'P7_BMS');
if (!bms) return { err: 'no P7_BMS', before };
const reordered = [bms, ...mine.filter(p => p.uuid !== bms.uuid)];
const ok = await eda.dmt_Schematic.reorderSchematicPages(schUuid, reordered);
await eda.dmt_Project.waitForReady().catch(() => false);
const after = (await eda.dmt_Schematic.getSchematicInfo(schUuid)).page || [];
return { before, reorderOk: ok, after: after.map(p => p.name) };
