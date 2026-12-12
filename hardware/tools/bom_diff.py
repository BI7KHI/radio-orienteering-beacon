import subprocess, csv, io

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
REL = "hardware/bom/ARDF-Beacon-HW_BOM.csv"


def read(rev=None):
    if rev:
        p = subprocess.run(["git", "show", f"{rev}:{REL}"], cwd=ROOT, capture_output=True)
        raw = p.stdout
    else:
        raw = open(ROOT + "\\" + REL.replace("/", "\\"), "rb").read()
    for enc in ("utf-16", "utf-8-sig", "utf-8"):
        try:
            t = raw.decode(enc)
            if t.count("\t") > 20:
                break
        except Exception:
            continue
    rows = list(csv.reader(io.StringIO(t), delimiter="\t"))
    return rows


def summarize(rows, label):
    hdr = rows[0]
    body = [r for r in rows[1:] if r and r[0].strip().isdigit()]
    desig = sum(len([x for x in r[3].split(",") if x.strip()]) for r in body)
    nopart = [r[3] for r in body if not r[8].strip()]
    nofp = [r[3] for r in body if not r[4].strip()]
    noman = [r[3] for r in body if not r[6].strip()]
    print(f"{label}: rows={len(body)} designators={desig} no_supplier={len(nopart)} no_footprint={len(nofp)} no_mfr_part={len(noman)}")
    for x in nopart:
        print("   no supplier:", x)
    for x in nofp:
        print("   no footprint:", x)
    for x in noman:
        print("   no mfr part:", x)
    return {r[3]: r for r in body}


old = summarize(read("HEAD~1"), "HEAD~1")
new = summarize(read(None), "current")
for k in sorted(set(old) | set(new)):
    if k not in old:
        print("NEW  ", k, new[k][2], new[k][8])
    elif k not in new:
        print("GONE ", k, old[k][2], old[k][8])
    else:
        a, b = old[k], new[k]
        if a[2] != b[2] or a[8] != b[8] or a[4] != b[4] or a[6] != b[6]:
            print(f"CHG  {k}: part {a[8]} -> {b[8]} | mfrpart {a[6]} -> {b[6]} | fp {a[4]} -> {b[4]} | comment {a[2]} -> {b[2]}")
