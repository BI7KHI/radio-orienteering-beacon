// Fix manual-layout electrical issues:
//  P1: Q11.D (+12V_IN) dangling wire/label -> clean stub
//  P2: F1.1 disconnected from +12V_IN; remove duplicate auto-name wires $1N1040/$1N1041
//  P5: duplicate RC_FILT label
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const out = { P1: [], P2: [], P5: [] };
async function openPage(name) {
  const pg = (b.schematic.page || []).find(p => p.name === name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 30000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 900, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
}
async function rmWire(ctx, id) {
  try { const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: id }); return r.ok ? 'w-ok' : r.error; } catch (e) { return e.code; }
}
async function rmLbl(ctx, id) {
  try { const r = await eda.sch_SourcePrimitiveAttribute.removeNetLabel({ ...ctx, primitiveId: id }); return r.ok ? 'l-ok' : r.error; } catch (e) { return e.code; }
}
async function addWire(ctx, line, net) {
  try { const r = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line, net }); return r.ok ? 'add-ok' : r.error; } catch (e) { return e.code; }
}

// ---- P1 ----
let ctx = await openPage('P1_BMS');
out.P1.push(await rmWire(ctx, '452428c599d65ecb'));
out.P1.push(await rmLbl(ctx, '58e6b329c4d0a91b'));
out.P1.push(await addWire(ctx, [[240, 295], [240, 320]], '+12V_IN'));

// ---- P2 ----
ctx = await openPage('P2_Power');
out.P2.push(await rmWire(ctx, '1f54dbe57fb94fa3'));
out.P2.push(await rmWire(ctx, '83572fdba8d54b63'));
out.P2.push(await addWire(ctx, [[125, 400], [105, 400]], '+12V_IN'));

// ---- P5 ----
ctx = await openPage('P5_PA_3V5');
out.P5.push(await rmLbl(ctx, '5c1cb413ee5bbd6a'));

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
