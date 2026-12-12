import subprocess, csv, io

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
REL = "hardware/bom/ARDF-Beacon-HW_BOM.csv"


def rows(raw):
    t = raw.decode("utf-16")
    return list(csv.reader(io.StringIO(t), delimiter="\t"))


def summarize(rs):
    body = [r for r in rs[1:] if r and r[0].strip().isdigit()]
    m = {}
    desig = 0
    for r in body:
        refs = [x.strip() for x in r[3].split(",") if x.strip()]
        desig += len(refs)
        for ref in refs:
            m[ref] = r
    return body, desig, m


old = rows(subprocess.run(["git", "show", f"HEAD:{REL}"], cwd=ROOT, capture_output=True).stdout)
new = rows(open(ROOT + "\\" + REL.replace("/", "\\"), "rb").read())
ob, od, om = summarize(old)
nb, nd, nm = summarize(new)
print(f"HEAD: rows={len(ob)} designators={od} | now: rows={len(nb)} designators={nd}")
for k in sorted(set(om) | set(nm)):
    if k not in om:
        print("NEW  ", k, nm[k][2], nm[k][6], nm[k][8])
    elif k not in nm:
        print("GONE ", k, om[k][2], om[k][6], om[k][8])
    else:
        a, b = om[k], nm[k]
        if (a[2], a[4], a[6], a[8]) != (b[2], b[4], b[6], b[8]):
            print(f"CHG  {k}: {a[2]}|{a[6]}|{a[8]} -> {b[2]}|{b[6]}|{b[8]}")
