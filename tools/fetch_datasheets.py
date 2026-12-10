#!/usr/bin/env python3
"""Download datasheets with verification.

Each entry: key -> list of candidate URLs (tried in order).
A download is accepted only if the file starts with %PDF and PyMuPDF can
open it and report a page count.  Result written to assets/datasheet/_manifest.json
so the document can cite exact file names and page counts.
"""
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "datasheet")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/146.0 Safari/537.36")

TARGETS = {
    "ESP32-C3_series_datasheet": [
        "https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf",
    ],
    "ESP32-C3-MINI-1_datasheet": [
        "https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf",
    ],
    "Si5351A-B-C_datasheet": [
        "https://www.skyworksinc.com/-/media/Skyworks/SL/documents/public/data-sheets/Si5351-B.pdf",
        "https://www.silabs.com/documents/public/data-sheets/Si5351-B.pdf",
    ],
    "IRF510_datasheet": [
        "https://www.vishay.com/docs/91015/sihf510.pdf",
        "https://www.vishay.com/docs/91015/irf510.pdf",
    ],
    "UCC27517_datasheet": [
        "https://www.ti.com/lit/ds/symlink/ucc27517.pdf",
    ],
    "2SC3357_datasheet": [
        "https://ait-ic.com/wp-content/uploads/2024/07/2SC3357_V10.pdf",
    ],
    "2SC3356_datasheet": [
        "https://ait-ic.com/wp-content/uploads/2024/07/2SC3356_V10.pdf",
    ],
    "BD139_datasheet": [
        "https://www.st.com/resource/en/datasheet/bd139.pdf",
        "https://www.st.com/resource/en/datasheet/cd00001226.pdf",
    ],
    "TPS562201_datasheet": [
        "https://www.ti.com/lit/ds/symlink/tps562201.pdf",
    ],
    "AMS1117_datasheet": [
        "http://www.advanced-monolithic.com/pdf/ds1117.pdf",
    ],
    "AO3401A_datasheet": [
        "https://www.aosmd.com/pdfs/datasheet/AO3401.pdf",
    ],
    "SSD1306_datasheet": [
        "https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf",
    ],
    "TPS54331_datasheet": [
        "https://www.ti.com/lit/ds/symlink/tps54331.pdf",
    ],
    "TLV9061_datasheet": [
        "https://www.ti.com/lit/ds/symlink/tlv9061.pdf",
    ],
    "BAT54_datasheet": [
        "https://www.vishay.com/docs/85658/bat54.pdf",
    ],
    "SMBJ_datasheet": [
        "https://www.vishay.com/docs/88393/smbj.pdf",
    ],
}


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", "")


def pdf_info(data):
    """Return (pages, title) or raise."""
    import fitz  # PyMuPDF, bundled
    import io
    doc = fitz.open(stream=data, filetype="pdf")
    title = (doc.metadata or {}).get("title") or ""
    pages = doc.page_count
    first = doc[0].get_text()[:4000]
    doc.close()
    return pages, title.strip(), first


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s)[:80]


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = {}
    mpath = os.path.join(OUT, "_manifest.json")
    if os.path.exists(mpath):
        manifest = json.load(open(mpath, encoding="utf-8"))

    for key, urls in TARGETS.items():
        name = slug(key) + ".pdf"
        dest = os.path.join(OUT, name)
        if os.path.exists(dest) and os.path.getsize(dest) > 20000:
            print(f"[skip] {name}")
            continue
        ok = False
        for url in urls:
            try:
                data, ctype = fetch(url)
            except Exception as e:  # noqa: BLE001
                print(f"[fail] {key} <- {url}: {type(e).__name__} {e}")
                continue
            if not data.startswith(b"%PDF"):
                print(f"[fail] {key} <- {url}: not a PDF ({len(data)}B, {ctype})")
                continue
            try:
                pages, title, head = pdf_info(data)
            except Exception as e:  # noqa: BLE001
                print(f"[fail] {key} <- {url}: unparsable PDF ({e})")
                continue
            with open(dest, "wb") as f:
                f.write(data)
            manifest[key] = {
                "file": name,
                "url": url,
                "bytes": len(data),
                "pages": pages,
                "pdf_title": title,
                "sha256": hashlib.sha256(data).hexdigest()[:16],
                "head": " ".join(head.split())[:160],
            }
            print(f"[ok]   {name}  {pages}p  {len(data)//1024}KB  {title[:60]}")
            ok = True
            break
        if not ok:
            print(f"[MISS] {key}")

    json.dump(manifest, open(mpath, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"\nmanifest -> {mpath}  ({len(manifest)} entries)")


if __name__ == "__main__":
    sys.exit(main())
