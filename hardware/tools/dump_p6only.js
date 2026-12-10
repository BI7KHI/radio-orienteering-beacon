// Dump P6 pins with ONLY P6 open (canvas frame authority)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ITEMS = [{"id": "d4187130d32aaf3c", "ref": "L13"}, {"id": "844dddf23ee1dd2f", "ref": "C30"}, {"id": "07dbf64080757180", "ref": "L14"}, {"id": "3e3fcb398db7d152", "ref": "C31"}, {"id": "031a6e8442e47a70", "ref": "L15"}, {"id": "ef816d4dbe1f234c", "ref": "C32"}, {"id": "d876d7f63de4361b", "ref": "L16"}, {"id": "f22ac475496210f5", "ref": "Q3"}, {"id": "433e026597159c88", "ref": "R17"}, {"id": "fe307a2b9f84dc91", "ref": "R18"}, {"id": "6e2a46c837473801", "ref": "C33"}, {"id": "141ffef999c35623", "ref": "R19"}, {"id": "e452b91a589638dd", "ref": "L17"}, {"id": "08aa125524e0cd24", "ref": "R20"}, {"id": "16b081b51e075849", "ref": "C34"}, {"id": "7692b05893dab5d1", "ref": "L18"}, {"id": "bb63a98653080893", "ref": "C35"}, {"id": "f3eabdfae2d49042", "ref": "C36"}, {"id": "734533ab3359c1d7", "ref": "Q4"}, {"id": "a0c1155961bce094", "ref": "Q5"}, {"id": "f2d1ddd3e0366dd6", "ref": "R30"}, {"id": "e334490696c0f39c", "ref": "R35"}, {"id": "8be4e2fbbd9c3860", "ref": "R7"}, {"id": "88b2c0e5a091e656", "ref": "R8"}, {"id": "bf1f081c542d5cdb", "ref": "L19"}, {"id": "a0e74a0e405a349f", "ref": "C38"}, {"id": "f8a648a6c911b3c7", "ref": "L8"}, {"id": "239335b3f9e1c280", "ref": "C39"}, {"id": "cd7e025bfc7cbff9", "ref": "L9"}, {"id": "3c90bffbcdbf717b", "ref": "C40"}, {"id": "1460986946718817", "ref": "L10"}, {"id": "3eaa971cb42890dc", "ref": "C41"}, {"id": "5c36acbfa2cb5afe", "ref": "L11"}, {"id": "55486d0dcd7e64c0", "ref": "J6"}, {"id": "8d33849db4faa2bf", "ref": "Q6"}, {"id": "7bf4b959fc5e44ce", "ref": "Q7"}, {"id": "e388beb088ec47f6", "ref": "R12"}, {"id": "ba3461d0ce58d44d", "ref": "R11"}, {"id": "45442ab197a42349", "ref": "R9"}, {"id": "2e3df92938ba528c", "ref": "R10"}, {"id": "fcebfedbb8ae0c3a", "ref": "C42"}, {"id": "eae18ab47fc76859", "ref": "R63"}, {"id": "ed246bd740e83098", "ref": "U7"}];
for (const p of (b.schematic.page || [])) {
  if (p.name !== 'P6_PA_144') await eda.dmt_EditorControl.closeDocument(p.uuid).catch(() => {});
}
await new Promise(r => eda.sys_Timer.setTimeoutTimer('c', 1200, r));
const pg = (b.schematic.page || []).find(p => p.name === 'P6_PA_144');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1500, r));
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: pg.name };
const out = [];
for (const it of ITEMS) {
  try {
    const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: it.id });
    if (g.ok) out.push({ page: 'P6_PA_144', ref: it.ref, id: it.id, pins: g.value.map(p => ({ n: p.pinName, num: p.pinNumber, x: p.x, y: p.y, side: p.side, pinId: p.pinId })) });
  } catch (e) {}
}
return out;
