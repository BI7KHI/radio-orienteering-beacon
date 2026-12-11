import hashlib
import io
import json
import os

import pymupdf

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
DS = os.path.join(ROOT, "assets", "datasheet")
MAN = os.path.join(DS, "_manifest.json")

NEW = {
    "IP2365_datasheet": {
        "file": "IP2365_datasheet.pdf",
        "url": "https://datasheet.lcsc.com/datasheet/pdf/5a688a65bf8752d9da0d1eafb7d9f011.pdf?productCode=C2763591",
    },
    "BQ25792_datasheet": {
        "file": "BQ25792_datasheet.pdf",
        "url": "https://datasheet.lcsc.com/datasheet/pdf/a17d59ca5f17f1eaf73a05474fc586d8.pdf?productCode=C2862876",
    },
    "CH224D_datasheet": {
        "file": "CH224D_datasheet.pdf",
        "url": "https://datasheet.lcsc.com/datasheet/pdf/4f12eebccb4eda2c0038806df0155265.pdf?productCode=C3975094",
    },
    "IRF510PBF_datasheet": {
        "file": "IRF510PBF_datasheet.pdf",
        "url": "https://datasheet.lcsc.com/datasheet/pdf/c7e1f6326c433169c31f882badbeba38.pdf?productCode=C727603",
    },
    "S9013_datasheet": {
        "file": "S9013_datasheet.pdf",
        "url": "https://datasheet.lcsc.com/datasheet/pdf/792bee70504830d47e81b22d5ffe09f4.pdf?productCode=C239009",
    },
}

man = json.loads(io.open(MAN, encoding="utf-8-sig").read())
added = []
for key, info in NEW.items():
    p = os.path.join(DS, info["file"])
    if not os.path.exists(p):
        print("MISSING", info["file"])
        continue
    raw = open(p, "rb").read()
    doc = pymupdf.open(p)
    head = doc[0].get_text().replace("\n", " ").strip()[:180]
    man[key] = {
        "file": info["file"],
        "url": info["url"],
        "bytes": len(raw),
        "pages": len(doc),
        "pdf_title": (doc.metadata or {}).get("title", "") or "",
        "sha256": hashlib.sha256(raw).hexdigest()[:16],
        "head": head,
    }
    added.append(key)
io.open(MAN, "w", encoding="utf-8").write(json.dumps(man, ensure_ascii=False, indent=2))
print("added", added, "-> total", len(man))
