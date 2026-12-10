#!/usr/bin/env python3
"""Human-edit gate for the LCEDA schematic pages.

Compares the current .esch2 files against a baseline manifest that the Agent
updates after every successful write.  Any page whose sha256 differs from the
baseline was modified outside the Agent (i.e. by a human in the GUI).

Usage:
  python human_check.py            # report changed pages (exit 1 if any)
  python human_check.py --accept   # accept current state as the new baseline
"""
import hashlib
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCH = os.path.join(ROOT, "hardware", "eda", "ARDF-Beacon-HW", "sch", "Schematic1")
MANIFEST = os.path.join(ROOT, "hardware", "docs", "_work", "_agent_manifest.json")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def scan():
    out = {}
    for name in sorted(os.listdir(SCH)):
        if not name.endswith(".esch2"):
            continue
        p = os.path.join(SCH, name)
        out[name[:-6]] = {"sha256": digest(p), "mtime": int(os.path.getmtime(p))}
    return out


def main():
    accept = "--accept" in sys.argv
    current = scan()
    manifest = {}
    if os.path.exists(MANIFEST):
        manifest = json.load(open(MANIFEST, encoding="utf-8"))

    if accept:
        now = time.strftime("%Y-%m-%d %H:%M:%S")
        for page in current:
            current[page]["agent_write_at"] = now
        json.dump(current, open(MANIFEST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("baseline accepted: %d pages" % len(current))
        return 0

    changed, added = [], []
    for page, info in current.items():
        base = manifest.get(page)
        if base is None:
            added.append(page)
        elif base.get("sha256") != info["sha256"]:
            changed.append(page)

    if changed or added:
        print("!! HUMAN EDITS DETECTED - review before any bulk script")
        for p in changed:
            b, c = manifest[p], current[p]
            print("  modified: %-14s mtime %s -> %s" % (
                p, time.strftime("%H:%M:%S", time.localtime(b.get("mtime", 0))),
                time.strftime("%H:%M:%S", time.localtime(c["mtime"]))))
        for p in added:
            print("  new page: %s" % p)
        print("-> review the differences, then run: python human_check.py --accept")
        return 1

    print("clean: %d pages match the agent baseline" % len(current))
    return 0


if __name__ == "__main__":
    sys.exit(main())
