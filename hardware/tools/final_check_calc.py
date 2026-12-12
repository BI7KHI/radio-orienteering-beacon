import csv, io, json, math, cmath

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
# BOM by ref
raw = open(ROOT + r"\hardware\bom\ARDF-Beacon-HW_BOM.csv", "rb").read()
bom = list(csv.reader(io.StringIO(raw.decode("utf-16")), delimiter="\t"))
byref = {}
for r in bom[1:]:
    if not r or not r[0].strip().isdigit():
        continue
    for ref in [x.strip() for x in r[3].split(",") if x.strip()]:
        byref[ref] = {"comment": r[2], "fp": r[4], "value": r[5], "mfr": r[6], "lcsc": r[8]}

# netlist
t = open(ROOT + r"\hardware\docs\_work\_nets_std5.json", encoding="utf-8-sig", errors="replace").read()
i = t.find('{"ok"')
rows = json.loads(t[i:])["value"]
pin = {p: r["name"] for r in rows for p in r["pins"]}

print("BOM refs", len(byref), "nets", len(rows), "single", [r['name'] for r in rows if r['count'] == 1])
print("C99", [k for k, v in byref.items() if v["lcsc"].startswith("C99")])

checks = {
    "R59": ("10.5k", "BQ25792 PROG 3S/1.5MHz"), "R55": ("47k", "ILIM top"), "R56": ("100k", "ILIM bottom"),
    "L1": ("1uH", "BQ25792 1.5MHz"), "R43": ("10mR", "BMS sense"), "R40": ("33R", "cell filter"),
    "R80": ("100R", "SRP filter"), "R81": ("100R", "SRN filter"), "R57": ("10k", "TS_CHG"),
    "R46": ("10k", "TS_BMS"), "R68": ("470k", "RLD"), "R69": ("100k", "OCDP"),
    "R70": ("1k", "RVDD"), "R72": ("4.7k", "CHG gate"), "R71": ("1k", "DSG gate"),
    "R73": ("1M", "RGS DSG"), "R74": ("3.3M", "RGS CHG"), "R75": ("10M", "CTRC"), "R76": ("10M", "CTRD"),
    "R58": ("100R", "BATP"), "R1": ("56k", "5V FB top"), "R2": ("10k", "5V FB bottom"),
    "L20": ("4.7uH", "TPS562201"), "F1": ("1210L150", "PTC 1.5A"), "R21": ("100k", "VBATT top"),
    "R22": ("30k", "VBATT bottom"), "R23": ("10k", "NTC pull"), "R26": ("22R", "USB D+"), "R27": ("22R", "USB D-"),
    "R28": ("5.1k", "CC1"), "R29": ("5.1k", "CC2"), "R34": ("1k", "buzzer base"),
    "R14": ("100k", "PA FB top"), "R15": ("11k", "PA FB bottom"), "R6": ("22k", "COMP R"), "C24": ("22nF", "COMP C"),
    "R83": ("47k", "FSW"), "R84": ("100k", "EN top"), "R85": ("22k", "EN bottom"), "R86": ("50mR", "RSNS"),
    "L13": ("4.7uH", "TPS552872"), "C77": ("22uF", "VOUT"), "C78": ("4.7uF", "VCC"), "C13": ("1.2nF", "LPF3"),
    "C28": ("1.2nF", "LPF1"), "C26": ("200pF", "tank"), "C29": ("1.1nF", "LPF2"), "C14": ("1.1nF", "LPF4"),
    "C83": ("4.7pF", "Y1 XA"), "C84": ("4.7pF", "Y1 XB"), "R87": ("1k", "FWD atten"), "R88": ("1k", "REV atten"),
    "R64": ("10k", "FWD series"), "R66": ("10k", "REV series"), "D10": ("1N4148W", "buzzer flyback"),
    "R90": ("10k", "IO2 pull-up"),
}
bad = []
for ref, (want, note) in checks.items():
    v = byref.get(ref, {})
    got = (v.get("comment", "") + " " + v.get("mfr", "")).lower()
    if want.lower() not in got:
        bad.append((ref, want, v.get("comment"), v.get("mfr")))
print("BOM value mismatches:", bad)

# LPF ABCD, Q=50
def ind(f, L, q=50):
    w = 2 * math.pi * f
    return 1j * w * L + w * L / q

def cap(f, C, q=1000):
    w = 2 * math.pi * f
    return 1 / (1j * w * C) + 1 / (w * C * q)

L = {"L6": 1e-6, "L12": 2.2e-6, "L3": 4.7e-6, "L7": 4.7e-6, "L4": 2.2e-6}
C = {"C28": 1.2e-9, "C29": 1.1e-9, "C13": 1.2e-9, "C14": 1.1e-9}

def s21(f):
    # chain L6 (series), C28 shunt, L12 series, C29 shunt, L3 series, C13 shunt, L7 series, C14 shunt, L4 series
    ABCD = [[1, 0], [0, 1]]
    def mul(M, N):
        return [[M[0][0]*N[0][0]+M[0][1]*N[1][0], M[0][0]*N[0][1]+M[0][1]*N[1][1]],
                [M[1][0]*N[0][0]+M[1][1]*N[1][0], M[1][0]*N[0][1]+M[1][1]*N[1][1]]]
    seq = [("L", "L6"), ("C", "C28"), ("L", "L12"), ("C", "C29"), ("L", "L3"), ("C", "C13"), ("L", "L7"), ("C", "C14"), ("L", "L4")]
    for typ, name in seq:
        Z = ind(f, L[name]) if typ == "L" else cap(f, C[name])
        M = [[1, Z], [0, 1]] if typ == "L" else [[1, 0], [1 / Z, 1]]
        ABCD = mul(M, ABCD)
    A, B, Cc, D = ABCD[0][0], ABCD[0][1], ABCD[1][0], ABCD[1][1]
    Z0 = 50
    return 2 / (A + B / Z0 + Cc * Z0 + D)

print("LPF S21/dB:")
for f in (3.51e6, 3.55e6, 3.60e6, 7.02e6, 10.53e6):
    print(f"  {f/1e6:.2f} MHz {20*math.log10(abs(s21(f))):.2f}")

print("tank f0", 1 / (2 * math.pi * math.sqrt(10e-6 * 200e-12)) / 1e6, "MHz")
print("Vout TPS552872", 1.2 * (1 + 100e3 / 11e3))
print("RSNS limit", 0.05 / 0.05, "A")
print("EN threshold", 1.23 * (1 + 100e3 / 22e3))
print("F1 load at 4W", (7.27 / 12 + 0.2), "A")
print("detector Vpk at 4W", math.sqrt(2 * 50 * 4) * 1e3 / (11e3), "V")

# Y1 CL estimate: internal 10pF + external 4.7pF each -> 2.35pF + stray 1pF
print("Y1 CL est", 10 + 2.35 + 1, "pF (target 12pF)")

# key nets
for n in ["+12V", "+PA35V", "VOUT_BB", "GATE_KEY", "KEY_PA", "KEY_PA_MCU", "LPF1", "LPF3", "ANT_3V5"]:
    print("NET", n, [p for p in pin if pin[p] == n])
