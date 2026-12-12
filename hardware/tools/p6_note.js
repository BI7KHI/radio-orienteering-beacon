const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P6_Antenna' };
const out = {};
out.rm = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: '990171155187889e' });
out.add = await eda.sch_SourcePrimitiveText.add({
  ...ctx, x: 20, y: 222,
  text: 'VSWR coupler: TBD - tandem match (2 ferrite transformers, 50 ohm terminations) required; currently FWD (R64 10k+R87 1k) and REV (R66 10k+R88 1k) share ANT_3V5 node -> directivity 0 (F-09). Detector divider ~1/11 keeps TLV9061 input < 3.8 V.'
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1000, r));
return out;
