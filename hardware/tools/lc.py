#!/usr/bin/env python3
"""Minimal reliable LCEDA Pro CLI driver.

PowerShell drops the stdout of this GUI-subsystem binary; subprocess capture works.
Usage:
  python lc.py open  <project.eprj3>            -> prints session id
  python lc.py list
  python lc.py run   <session> <script.js>      -> prints JSON envelope
  python lc.py close <session>
"""
import json
import subprocess
import sys

EXE = r"C:\Program Files (x86)\lceda-pro\lceda-pro.exe"


def call(args, timeout=600):
    r = subprocess.run([EXE] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    out = (r.stdout or "").strip()
    try:
        return json.loads(out[out.find("{"):])
    except Exception:
        return {"ok": False, "raw": out[:4000], "stderr": (r.stderr or "")[:2000],
                "rc": r.returncode}


def main():
    cmd = sys.argv[1]
    if cmd == "open":
        path = sys.argv[2].replace("\\", "/")
        res = call(["open", "--path", path, "--headless", "true"], timeout=180)
        print(json.dumps(res, ensure_ascii=False))
    elif cmd == "list":
        print(json.dumps(call(["session", "list"]), ensure_ascii=False))
    elif cmd == "run":
        res = call(["invoke", "--session", sys.argv[2], "--code-file", sys.argv[3],
                    "--ext-uuid", "eda", "--timeout", "240000"], timeout=300)
        print(json.dumps(res, ensure_ascii=False))
    elif cmd == "close":
        print(json.dumps(call(["session", "close", "--session", sys.argv[2], "--destroy"]),
                         ensure_ascii=False))
    else:
        print("unknown command")


if __name__ == "__main__":
    main()
