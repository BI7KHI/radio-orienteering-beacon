import hashlib
import json
import os
import shutil

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
SRC = os.path.join(ROOT, "hardware", "docs", "_work", "fet_candidates")
DST = os.path.join(ROOT, "assets", "datasheet")
MAN = os.path.join(DST, "_manifest.json")

items = [
    ("DMN3051L", "DMN3051L_datasheet.pdf", "DMN3051L-7 (30V, VGS ±20V, 5.8A, SOT-23)",
     "https://datasheet.lcsc.com/datasheet/pdf/4eb884a1c49a59666e616cb80d7cd788.pdf", "C155348"),
    ("AO3406", "AO3406_datasheet.pdf", "AO3406 (30V, VGS ±20V, 3.6A, SOT-23) — alternate",
     "https://datasheet.lcsc.com/datasheet/pdf/6293bea87ba917523c1d301d90d2a9a0.pdf", "C88051"),
]
manifest = json.load(open(MAN, encoding="utf-8"))
for src_name, dst_name, desc, url, code in items:
    src = os.path.join(SRC, src_name + ".pdf")
    dst = os.path.join(DST, dst_name)
    if not os.path.exists(src):
        print("missing source", src)
        continue
    shutil.copyfile(src, dst)
    data = open(dst, "rb").read()
    manifest[dst_name.replace(".pdf", "")] = {
        "file": dst_name,
        "url": url,
        "lcsc": code,
        "pages": None,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "note": desc,
        "saved": "2026-12-12",
    }
    print("saved", dst_name, len(data), "bytes")
    # pages via pymupdf if available
    try:
        import pymupdf
        manifest[dst_name.replace(".pdf", "")]["pages"] = len(pymupdf.open(dst))
    except Exception:
        pass
json.dump(manifest, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("manifest keys:", len(manifest))
