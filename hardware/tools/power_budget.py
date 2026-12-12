#!/usr/bin/env python3
"""ARDF beacon power supply comparison calculator.

Computes battery-side power for the 3.5 MHz single-band beacon and endurance
for candidate packs (3S Li-ion 18650/21700, AA/D alkaline, NiMH AA).
See hardawre/docs/POWER-SOURCE-COMPARISON.md for assumptions and sources.

Run: python power_budget.py
"""

# ---- load model (battery-side power, W) ----
# PA (IRF510 Class-C, RF-CALC): 12 V/4 W -> Idc 606 mA (7.27 W);
# 1 W at Vdd=6 V -> Idc = 2P/Vdd = 0.33 A (2.0 W). TPS54331 eta=87 %.
PA_DC = {4.0: 7.27, 1.0: 2.0}
REG_EFF = 0.87        # TPS54331 (PA rail)
SYS_W = 0.45          # MCU+BLE+OLED+Si5351+5V/3V3 regulators (battery side)

def batt_power(rf_w):
    return PA_DC[rf_w] / REG_EFF + SYS_W

# ---- modes (avg battery power, W) ----
P4 = batt_power(4.0)          # 常发 4 W
P1 = batt_power(1.0)          # 常发 1 W
M5 = 0.20 * P4 + 0.80 * SYS_W # 5 min 周期发 1 min @4 W
MS = 0.20 * P1 + 0.80 * SYS_W # 1 min 周期发 12 s @1 W
MODES = [("常发 4 W", P4), ("5min周期@4W", M5), ("常发 1 W", P1), ("短周期@1W", MS)]

# ---- packs: label -> (Wh usable @4W mode, Wh usable @1W mode, weight g, cost CNY, can_4W)
PACKS = [
    ("3S1P 21700 5000mAh (50E)", 50.0, 50.0, 210, 75, True),
    ("3S1P 18650 3000mAh (现)", 30.0, 30.0, 141, 36, True),
    ("8xAA 碱性 12V", None, 16.0, 184, 20, False),
    ("8xD 碱性 12V", None, 100.0, 1120, 48, False),
    ("10xAA 碱性 15V", 11.0, 15.0, 230, 25, True),
    ("10xD 碱性 15V", 75.0, 130.0, 1400, 60, True),
    ("10xAA NiMH 12V 可充", None, 25.0, 300, 90, False),
]

print("battery-side power (W):")
for name, w in MODES:
    print("  %-16s %5.2f" % (name, w))

print("\nendurance (h):")
print("  %-28s %7s %7s %7s %7s" % ("pack", "4W", "5min", "1W", "short"))
for label, wh4, wh1, wt, cost, can4 in PACKS:
    vals = []
    if can4 and wh4 is not None:
        vals.append(wh4 / P4)
    else:
        vals.append(None)
    vals.append(wh4 / M5 if (can4 and wh4 is not None) else None)
    vals.append(wh1 / P1)
    vals.append(wh1 / MS)
    cells = ["%7.1f" % v if v is not None else "      —" for v in vals]
    print("  %-28s%s" % (label, "".join(cells)))
    print("    energy %.0f/%.0f Wh (4W/1W), weight %.0f g, CNY %.0f" % (wh4 or 0, wh1, wt, cost))
