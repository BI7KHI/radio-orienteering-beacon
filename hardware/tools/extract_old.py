import subprocess, os

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"
SCH = "hardware/eda/ARDF-Beacon-HW/sch/Schematic1"
OUT = os.path.join(ROOT, "hardware", "docs", "_work", "_fmtcompare", "old2")
os.makedirs(OUT, exist_ok=True)
for p in ["P1_BMS", "P2_Power", "P3_MCU", "P4_Synth", "P5_PA_3V5", "P6_Antenna"]:
    r = subprocess.run(["git", "show", f"HEAD~1:{SCH}/{p}.esch2"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    open(os.path.join(OUT, p + ".esch2"), "w", encoding="utf-8", newline="").write(r.stdout)
    print(p, len(r.stdout))
