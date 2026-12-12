#!/usr/bin/env python3
"""Extract text from every datasheet PDF into <out>/<name>.txt for grepping."""
import os
import sys

import pymupdf

SRC = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
for name in sorted(os.listdir(SRC)):
    if not name.lower().endswith(".pdf"):
        continue
    dest = os.path.join(OUT, name[:-4] + ".txt")
    if os.path.exists(dest) and os.path.getmtime(dest) > os.path.getmtime(os.path.join(SRC, name)):
        continue
    try:
        doc = pymupdf.open(os.path.join(SRC, name))
        txt = "\n".join(f"\n=== page {i+1}\n" + p.get_text() for i, p in enumerate(doc))
        open(dest, "w", encoding="utf-8").write(txt)
        print(f"{name}: {len(doc)} pages, {len(txt)} chars")
    except Exception as e:
        print(f"{name}: ERR {e}")
