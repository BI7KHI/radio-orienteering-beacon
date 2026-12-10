// dump pins of one page: read component ids from the page's .esch2 is not possible here,
// so walk all components on the page via the project tree.
const PAGE = "P7_BMS";
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const pg = (b.schematic.page || []).find(p => p.name === PAGE);
if (!pg) return { err: 'no page' };
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const ids = {"J9": "a7eb2215d135e5cf", "C40": "5087dfa0ae131ae1", "C41": "c8cbc7b6db172cec", "C42": "1a40b120d39845c5", "C43": "54efa70f7b106c4f", "R40": "c29260d08e5e698e", "R41": "83f2bb0c89034a6c", "R42": "ab5c5a9923d91c83", "RT2": "7036692a26c68314", "U10": "18439730cf71d3c8", "Q9": "f630b9eb17512da8", "Q10": "2a884b9441359afb", "R43": "1024e3a865d3bc21", "U11": "e28ccc1f0ca6d57f", "J10": "7426fd6268e26e77", "U12": "cae864d7b14a6564", "Q11": "ec70008768add669", "SW3": "bf7f0e398e98e04f", "J11": "209cc0d2494925b4", "R44": "6cbdc5f03f748830", "R45": "9597ed9119bc64e0", "R46": "55851a0d74079c4c", "R47": "1e24c312ce6b952b", "C44": "a3abba6a10dc1a2d", "C45": "459c7703937de0be", "C46": "bb31e3d58e15ec1c", "C47": "1e0f70f356eb3210"};
const out = [];
for (const [ref, id] of Object.entries(ids)) {
  const g = await eda.sch_SourcePin.getGeometry({ ...ctx, primitiveId: id });
  if (!g.ok) { out.push({ ref, err: g.error.code }); continue; }
  out.push({ ref, id, pins: g.value.map(p => ({ n: p.pinName, x: p.x, y: p.y })) });
}
return out;
