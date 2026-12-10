#!/usr/bin/env python3
"""Hide the printed net name on every wire group.

The reference project stores most `NET` attributes with `valueVisible:false`
(only a few are shown on purpose).  The API cannot change attribute visibility,
so this is done as a targeted text edit of the .esch2 records while the project
is closed.  Net names stay in the data, so connectivity is unaffected.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")


def main():
    total = 0
    for path in sorted(glob.glob(os.path.join(SCH, "*.esch2"))):
        out, changed = [], 0
        for ln in open(path, encoding="utf-8-sig"):
            s = ln.rstrip("\n")
            if '"type":"ATTR"' in s and '"key":"NET"' in s and '"valueVisible":true' in s:
                s = s.replace('"valueVisible":true', '"valueVisible":false')
                changed += 1
            out.append(s)
        if changed:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(out) + "\n")
        print("%-16s hidden %d net names" % (os.path.basename(path), changed))
        total += changed
    print("total hidden:", total)


if __name__ == "__main__":
    main()
