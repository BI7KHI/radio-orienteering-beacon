// RF simplification step 2: remove 144 MHz leftovers on P4 (J3/CLK1), P7 (J8/D8/R65), P3 (U12/TONE_1K)
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pageOf = name => (b.schematic.page || []).find(p => p.name === name);
const out = { stages: [] };
async function openPage(name) {
  const pg = pageOf(name);
  await eda.dmt_EditorControl.openDocument(pg.uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 20000).catch(() => false);
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 20000 }).catch(() => false);
  await new Promise(r => eda.sys_Timer.setTimeoutTimer('w', 700, r));
  return { projectId: info.uuid, schematicName: b.schematic.name, pageName: name };
}
async function detail(ctx, id) {
  for (let i = 0; i < 3; i++) {
    const d = await eda.sch_SourcePrimitiveComponent.get({ ...ctx, primitiveId: id });
    if (d.ok && d.value && d.value.pins) return d.value;
    await new Promise(r => eda.sys_Timer.setTimeoutTimer('r' + i, 600, r));
  }
  return null;
}
async function cutPins(ctx, id, nums) {
  const d = await detail(ctx, id);
  if (!d) return [];
  const res = [];
  for (const num of nums) {
    const p = (d.pins || []).find(x => x.pinNumber === num);
    if (!p) { res.push({ num, err: 'no pin' }); continue; }
    try { const r = await eda.sch_SourcePrimitiveWire.removePinWires({ ...ctx, primitiveId: id, pinId: p.pinId }); res.push({ num, removed: r.ok ? r.value.removedWires : r.error }); }
    catch (e) { res.push({ num, err: e.code }); }
  }
  return res;
}
async function removeComp(ctx, id) {
  try { const r = await eda.sch_SourcePrimitiveComponent.remove({ ...ctx, primitiveId: id }); return r.ok ? 1 : r.error; } catch (e) { return e.code; }
}
async function stub(ctx, id, num, net, dx) {
  const d = await detail(ctx, id);
  if (!d) return { num, err: 'no detail' };
  const p = (d.pins || []).find(x => x.pinNumber === num);
  if (!p) return { num, err: 'no pin' };
  const step = dx !== undefined ? dx : ((p.x >= d.x) ? 15 : -15);
  try { const w = await eda.sch_SourcePrimitiveWire.add({ ...ctx, line: [[p.x, p.y], [p.x + step, p.y]], net }); return { num, net, ok: w.ok ? 1 : w.error }; }
  catch (e) { return { num, net, err: e.code }; }
}

// ---- P4: remove J3, free CLK1 ----
let ctx = await openPage('P4_Synth');
out.stages.push({ page: 'P4', cutU4: await cutPins(ctx, '764cb77abf2fdbb2', ['9']), cutJ3: await cutPins(ctx, 'da0cf26f16dc1f63', ['1', '2']) });
out.stages.push({ page: 'P4', delJ3: await removeComp(ctx, 'da0cf26f16dc1f63') });
out.stages.push({ page: 'P4', ncU4_9: await (async () => {
  const d = await detail(ctx, '764cb77abf2fdbb2');
  const p = d && (d.pins || []).find(x => x.pinNumber === '9');
  if (!p) return 'no pin';
  try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: '764cb77abf2fdbb2', pinId: p.pinId, noConnect: true }); return r.ok ? 1 : r.error; } catch (e) { return e.code; }
})() });

// ---- P7: remove J8, D8, R65; keep TX_REV on D5/R66 ----
ctx = await openPage('P7_Antenna');
const J8 = '257e0e3e809a94d1', D8 = '83d1f02c68e51a9d', R65 = '9456cecab35f6118';
const D5 = 'b1fffec8f3ef37de', R66 = '2a7815936510794d';
out.stages.push({ page: 'P7', cut: [
  ...(await cutPins(ctx, J8, ['1', '2', '3', '4', '5'])),
  ...(await cutPins(ctx, D8, ['1', '2'])),
  ...(await cutPins(ctx, R65, ['1', '2'])),
] });
out.stages.push({ page: 'P7', del: [await removeComp(ctx, J8), await removeComp(ctx, D8), await removeComp(ctx, R65)] });
out.stages.push({ page: 'P7', restub: [await stub(ctx, D5, '1', 'TX_REV'), await stub(ctx, R66, '2', 'TX_REV')] });

// ---- P3: remove MCP4725 (U12), free TXD0 ----
ctx = await openPage('P3_MCU');
out.stages.push({ page: 'P3', cutU12: await cutPins(ctx, '70e20f0cf11dbe7d', ['1', '2', '3', '4', '5', '6']), cutTXD: await cutPins(ctx, '1cd93c690491de29', ['31']) });
out.stages.push({ page: 'P3', delU12: await removeComp(ctx, '70e20f0cf11dbe7d') });
out.stages.push({ page: 'P3', ncTXD: await (async () => {
  const d = await detail(ctx, '1cd93c690491de29');
  const p = d && (d.pins || []).find(x => x.pinNumber === '31');
  if (!p) return 'no pin';
  try { const r = await eda.sch_SourcePin.setNoConnect({ ...ctx, primitiveId: '1cd93c690491de29', pinId: p.pinId, noConnect: true }); return r.ok ? 1 : r.error; } catch (e) { return e.code; }
})() });

await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 40000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return out;
