#!/usr/bin/env python3
"""Emit one apply-<page>.js per page from _rewire_plan.json.

Each script: removes every existing wire group on that page, then re-adds the
planned polylines, all sharing the net name of their geometric component.
Same-name wire groups DO merge into one net (verified with CLK_144).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAN = os.path.join(ROOT, "hardware", "docs", "_work", "_rewire_plan.json")
OUTDIR = os.path.join(ROOT, "lceda-harness", "probes")

CROSS_PAGE = {"CLK_3V5","CLK_144","TONE_1K","KEY_3V5","USB_DP","USB_DM",
              "ADC_VSWR_FWD","ADC_VSWR_REV","COUPLER_FWD","COUPLER_REV","ANT_3V5","ANT_144",
              "BOOT_KEY","USER_KEY","I2C_SCL","I2C_SDA","RTC_XIN","RTC_XOUT",
              "VBATT_SENSE","NTC_SENSE"}

TEMPLATE = """const PAGE = %(page)s;
const DELETE = %(delete)s;
const NETS = %(nets)s;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const b = info.data[0];
const ctx = { projectId: info.uuid, schematicName: b.schematic.name, pageName: PAGE };
const log = [];
let removed = 0, added = 0;
for (const g of DELETE) {
  const r = await eda.sch_SourcePrimitiveWire.remove({ ...ctx, primitiveId: g });
  if (r.ok) removed++; else log.push('rm:' + r.error.code);
}
for (const n of NETS) {
  for (const pl of n.polylines) {
    const opt = { ...ctx, line: pl };
    if (n.name) opt.net = n.name;
    const r = await eda.sch_SourcePrimitiveWire.add(opt);
    if (r.ok) added++; else log.push('add:' + r.error.code + ':' + n.name);
  }
}
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 }).catch(() => false);
await eda.sch_SourceDocument.waitForPersistReady({ timeoutMs: 30000 }).catch(() => false);
return { page: PAGE, removed, added, nets: NETS.length, log };
"""


def main():
    plan = json.load(open(PLAN, encoding="utf-8"))
    pages = sys.argv[1:] or list(plan.keys())
    for page in pages:
        v = plan[page]
        js = TEMPLATE % {
            "page": json.dumps(page, ensure_ascii=False),
            "delete": json.dumps(v["deleteGroups"], ensure_ascii=False),
            "nets": json.dumps([
                {
                    "name": (n["name"] if (n["name"] in CROSS_PAGE or (len(n["pins"]) == 1 and n["name"] and not n["name"].startswith("N_"))) else None),
                    "polylines": n["polylines"],
                }
                for n in v["nets"]
            ], ensure_ascii=False),
        }
        path = os.path.join(OUTDIR, "apply_%s.js" % page)
        with open(path, "w", encoding="utf-8") as f:
            f.write(js)
        print("wrote", path, len(v["nets"]), "nets")


if __name__ == "__main__":
    sys.exit(main())
