#!/usr/bin/env python3
"""Structural audit of the ARDF-Beacon-HW schematic from a CLI dump.

Usage: python audit_v1.py <dump.json>

The dump is the JSON envelope returned by the LCEDA `invoke` probe that returns
{project, pages, drc, netlist, bom}.  This script only reads: it builds the
component / net tables, checks structural invariants and writes
`_audit_struct.json` next to the dump.
"""
import collections
import json
import os
import sys

REQUIRED_PROPS = ("Designator", "Value", "FootprintName", "Manufacturer Part",
                  "Supplier Part", "Manufacturer")


def load(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8", "utf-16"):
        try:
            return json.loads(raw.decode(enc))
        except Exception:
            continue
    raise SystemExit("cannot decode dump")


def main(dump_path):
    d = load(dump_path)
    v = d.get("value", d)
    netlist = json.loads(v["netlist"]) if isinstance(v["netlist"], str) else v["netlist"]
    comps = netlist["components"]

    rows, nets, null_pins = [], collections.defaultdict(list), []
    for uid, c in comps.items():
        p = c.get("props", {})
        row = {
            "uid": uid,
            "ref": p.get("Designator"),
            "value": p.get("Value", ""),
            "mpn": p.get("Manufacturer Part", ""),
            "lcsc": p.get("Supplier Part", ""),
            "mfr": p.get("Manufacturer", ""),
            "footprint": p.get("FootprintName", ""),
            "desc": p.get("Description", ""),
            "in_bom": p.get("Add into BOM", ""),
            "pins": {},
        }
        for num, pi in (c.get("pinInfoMap") or {}).items():
            row["pins"][num] = pi.get("net")
            net = pi.get("net")
            if not net:  # None or "" both mean no named net (NC pin)
                null_pins.append(f"{row['ref']}.{num}")
            else:
                nets[net].append(f"{row['ref']}.{num}")
        rows.append(row)
    rows.sort(key=lambda r: (r["ref"] or ""))

    missing = [(r["ref"], k) for r in rows for k in REQUIRED_PROPS if not r.get(
        {"Designator": "ref", "Value": "value", "FootprintName": "footprint",
         "Manufacturer Part": "mpn", "Supplier Part": "lcsc",
         "Manufacturer": "mfr"}[k])]
    single = {k: v2 for k, v2 in nets.items() if len(v2) == 1}
    # suffix-N nets produced by the editor when a named net is split by a net flag
    suffixed = {k: v2 for k, v2 in nets.items() if "#" in k}

    by_page = collections.defaultdict(list)
    for r in rows:
        by_page[(r["ref"] or "?")[0]].append(r["ref"])

    out = {
        "component_count": len(rows),
        "net_count": len(nets),
        "pin_count": sum(len(r["pins"]) for r in rows),
        "single_pin_nets": single,
        "null_pins": null_pins,
        "suffixed_nets": suffixed,
        "missing_props": missing,
        "bom_rows": sum(1 for r in rows if r["in_bom"] == "yes"),
        "no_bom": [r["ref"] for r in rows if r["in_bom"] != "yes"],
        "drc": {k: (len(x["items"]) if isinstance(x.get("items"), list) else x.get("items"))
                for k, x in v.get("drc", {}).items()},
        "pages": [p["name"] for p in v.get("pages", [])],
        "bom_export": v.get("bom"),
    }
    print(json.dumps({k: out[k] for k in out if k not in ("single_pin_nets",)}, ensure_ascii=False, indent=1))
    print("\nsingle-pin nets:", json.dumps(single, ensure_ascii=False))
    json.dump(out, open(os.path.join(os.path.dirname(dump_path), "_audit_struct.json"), "w",
                        encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(rows, open(os.path.join(os.path.dirname(dump_path), "comps.json"), "w",
                         encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(dict(nets), open(os.path.join(os.path.dirname(dump_path), "nets.json"), "w",
                               encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.environ.get("TEMP", "."), "ardf-audit", "dump.json"))
