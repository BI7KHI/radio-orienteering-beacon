const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === 'P6_Antenna');
await eda.dmt_EditorControl.openDocument(pg.uuid);
await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid, 30000).catch(() => false);
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: 'P6_Antenna' };
const out = {};
out.rm = await eda.sch_SourcePrimitiveText.remove({ ...ctx, primitiveId: '5ed86c3c8b40e305' });
out.add = await eda.sch_SourcePrimitiveText.add({
  ...ctx, x: 20, y: 222,
  text: 'VSWR coupler (F-09): tandem match per docs/VSWR-COUPLER.md - TR1/TR2 1:12 on FT37-43, 50 ohm R89/R90 at FWD/REF samples, detectors direct (no divider). Current FWD/REV still share ANT_3V5; implement before layout.'
});
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await new Promise(r => eda.sys_Timer.setTimeoutTimer('s', 1000, r));
return out;
