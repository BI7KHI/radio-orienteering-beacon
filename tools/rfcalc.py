#!/usr/bin/env python3
"""Design calculations for the ARDF beacon transmitter.

Every number printed here is meant to be pasted into
assets/documents/Hardware-Solution.md, so the document and the
spreadsheet-free calculations cannot drift apart.

Run:  python tools/rfcalc.py
"""
import math

# ---------------------------------------------------------------- constants
C0 = 299_792_458.0
Z0 = 50.0
ETA0 = 376.730313668


def db(x):
    return 10 * math.log10(x)


def dbm(w):
    return 10 * math.log10(w * 1000)


def watts(dbm_):
    return 10 ** ((dbm_ - 30) / 10)


# ---------------------------------------------------------------- filters
def cheb_g(n, ripple_db):
    """Chebyshev low-pass prototype g-values g1..gn (Matthaei recursion)."""
    beta = math.log(1.0 / math.tanh(ripple_db / 17.37))
    gamma = math.sinh(beta / (2 * n))
    a = [math.sin((2 * k - 1) * math.pi / (2 * n)) for k in range(1, n + 1)]  # a1..an
    b = [gamma ** 2 + math.sin(k * math.pi / n) ** 2 for k in range(1, n + 1)]  # b1..bn
    g = [1.0]                                   # g0
    g.append(2 * a[0] / gamma)                  # g1
    for k in range(2, n + 1):
        g.append(4 * a[k - 1] * a[k - 2] / (b[k - 2] * g[k - 1]))
    return g[1:n + 1]


def lpf(n, ripple_db, fc, z0=Z0):
    g = cheb_g(n, ripple_db)
    parts = []
    for i, gi in enumerate(g):
        if i % 2 == 0:                      # series L
            parts.append(("L", gi * z0 / (2 * math.pi * fc)))
        else:                               # shunt C
            parts.append(("C", gi / (2 * math.pi * fc * z0)))
    return parts, g


def cheb_atten(n, ripple_db, f, fc):
    x = f / fc
    if x <= 1:
        return None
    eps = math.sqrt(10 ** (ripple_db / 10) - 1)
    # Tn outside the passband, |x|>1
    if abs(x) > 1:
        tn = math.cosh(n * math.acosh(x))
    else:
        tn = math.cos(n * math.acos(x))
    return 10 * math.log10(1 + (eps * tn) ** 2)


def report_filter(name, n, ripple, fc, freqs):
    parts, g = lpf(n, ripple, fc)
    print(f"\n== {name}: {n}-pole Chebyshev, {ripple} dB ripple, fc={fc/1e6:.3f} MHz")
    print("   g:", ", ".join(f"{v:.4f}" for v in g))
    for kind, val in parts:
        print(f"   {kind} {val*1e9:8.2f} n" if kind == "L" else f"   {kind} {val*1e12:8.2f} pF")
    for f in freqs:
        a = cheb_atten(n, ripple, f, fc)
        print(f"   @{f/1e6:8.3f} MHz  ({f/fc:5.2f} fc)  atten {a:7.1f} dB")


# ---------------------------------------------------------------- antennas
def short_monopole(h, f, a_wire=0.0035):
    """Capacitance, radiation resistance and loading inductance of a short
    vertical over a ground plane.  a_wire = 3.5 mm (telescopic whip, mid section)."""
    lam = C0 / f
    # capacitance of a thin cylinder above ground (Schelkunoff, h << lambda)
    c = 2 * math.pi * 8.8541878128e-12 * h / (math.log(2 * h / a_wire) - 1)
    xc = 1 / (2 * math.pi * f * c)
    # radiation resistance of a short monopole: Rr = 40*(pi*h/lambda)^2
    rr = 40 * (math.pi * h / lam) ** 2
    l_need = xc / (2 * math.pi * f)
    return c, xc, rr, l_need, lam


def dipole(f, k=0.95):
    lam = C0 / f
    return lam, lam / 2, lam / 2 * k, lam / 4 * k


# ---------------------------------------------------------------- link
def fspl(f, d_km):
    return 20 * math.log10(d_km) + 20 * math.log10(f / 1e6) + 32.4478


# ---------------------------------------------------------------- main
def main():
    print("=" * 78)
    print("1. FREQUENCY PLAN CHECK")
    print("=" * 78)

    hf_plan = [("B", 3.510e6), ("1", 3.535e6), ("2", 3.551e6),
               ("3", 3.567e6), ("4", 3.583e6), ("5", 3.600e6)]
    print("\n3.5 MHz: beacon-to-field >= 20 kHz (T2.6), field-to-field not")
    print("constrained (never simultaneous, T2.6 'simultaneously working')")
    for (na, fa), (nb, fb) in zip(hf_plan, hf_plan[1:]):
        print(f"   {na}->{nb}: {abs(fa-fb)/1e3:6.1f} kHz")
    print(f"   beacon-to-nearest-field: {abs(hf_plan[1][1]-hf_plan[0][1])/1e3:.1f} kHz")

    vhf_plan = [("B", 144.900e6), ("1", 144.500e6), ("2", 144.545e6),
                ("3", 144.590e6), ("4", 144.635e6), ("5", 144.680e6)]
    print("\n144 MHz: beacon-to-field > 200 kHz (T2.8)")
    for na, fa in vhf_plan[1:]:
        print(f"   B->{na}: {abs(fa - vhf_plan[0][1])/1e3:7.1f} kHz")
    for (na, fa), (nb, fb) in zip(vhf_plan[1:], vhf_plan[2:]):
        print(f"   {na}->{nb}: {abs(fa-fb)/1e3:7.1f} kHz (not simultaneous)")

    print("\n50 ppm window: 3.5 MHz -> +-%.0f Hz, 144 MHz -> +-%.1f kHz"
          % (3.6e6 * 50e-6, 144.9e6 * 50e-6 / 1e3))
    print("25 MHz XTAL +-20 ppm initial, +-20 ppm -20..70 C, NTC correction:")
    print("   residual target +-5 ppm -> +-%.0f Hz @3.6 MHz, +-%.0f Hz @144.9 MHz"
          % (3.6e6 * 5e-6, 144.9e6 * 5e-6))

    print("\n" + "=" * 78)
    print("2. LOW PASS FILTERS")
    print("=" * 78)
    report_filter("3.5 MHz PA output", 7, 0.1, 4.00e6,
                  [7.0e6, 10.5e6, 14.0e6, 17.5e6])
    report_filter("144 MHz Si5351 output (pre-PA)", 7, 0.1, 160e6,
                  [288e6, 433.5e6, 578e6])
    report_filter("144 MHz PA output", 7, 0.1, 160e6,
                  [289.8e6, 434.7e6])

    print("\n" + "=" * 78)
    print("3. 3.5 MHz POWER STAGE")
    print("=" * 78)
    for p_out, label in ((4.0, "design"), (5.0, "rule max")):
        vdd = 12.0
        r_opt = vdd ** 2 / (2 * p_out)     # class-C / class-E optimum load
        print(f"\n {label}: Pout={p_out} W  Vdd={vdd} V  Ropt={r_opt:.1f} ohm")
        eff = 0.55
        pdc = p_out / eff
        print(f"   assumed drain eff {eff*100:.0f}% -> Pdc={pdc:.2f} W, Idc={pdc/vdd*1000:.0f} mA")
        pd = pdc - p_out
        rth_jc, rth_ca = 3.5, 8.0
        print(f"   dissipation {pd:.2f} W, Rth_jc={rth_jc} Rth_ca={rth_ca} ->"
              f" Tj rise {(pd*(rth_jc+rth_ca)):.0f} C")
        lam = C0 / 3.55e6
        q = 12
        xl = r_opt * q
        tank_l = xl / (2 * math.pi * 3.55e6)
        tank_c = 1 / (2 * math.pi * 3.55e6 * xl)
        print(f"   tank: L={tank_l*1e6:.2f} uH  C={tank_c*1e12:.0f} pF  (Q={q}, Rp={r_opt:.0f} ohm)")
        # L match 12.5 -> 50
        rl = Z0
        qm = math.sqrt(rl / r_opt - 1)
        xs = qm * r_opt
        xp = rl / qm
        print(f"   L-match {r_opt:.0f}->50 ohm: series X={xs:.1f} ohm"
              f" (L={xs/(2*math.pi*3.55e6)*1e6:.3f} uH), shunt X={xp:.1f} ohm"
              f" (C={1/(2*math.pi*3.55e6*xp)*1e12:.0f} pF)")
        print(f"   gate drive: Qg~5.6 nC -> Ig={5.6e-9*3.55e6*1000:.1f} mA")

    print("\n keying envelope: RC 1.5 ms -> 10-90% {:.1f} ms, BW ~ {:.0f} Hz"
          .format(2.2 * 1.5, 1 / (3 * 1.5e-3)))

    print("\n" + "=" * 78)
    print("4. 144 MHz POWER STAGE")
    print("=" * 78)
    vdd = 12.0
    p_car = 0.30
    m = 0.75
    pep = p_car * (1 + m) ** 2
    print(f" carrier={p_car} W ({dbm(p_car):.1f} dBm), m={m:.0%} ->"
          f" PEP={pep:.2f} W ({dbm(pep):.1f} dBm)")
    for label, p in (("carrier", p_car), ("PEP", pep)):
        idi = p / 0.55 / vdd
        ipk = 4 * p / vdd
        print(f"   {label:7s}: Pdc={p/0.55:.2f} W  Iavg={idi*1000:.0f} mA"
              f"  Ipk(class C)~{ipk*1000:.0f} mA  per device(x2) {ipk*500:.0f} mA")
    print("   single 2SC3357 Imax=100 mA -> insufficient at PEP,"
          " therefore 2 devices in parallel with 1 ohm emitter ballast")
    pd_dev = (p_car / 0.55 - p_car) / 2
    print(f"   dissipation per device {pd_dev*1000:.0f} mW -> dTj={pd_dev*62.5:.0f} C"
          f" (Pc 1.2 W, Rth_ja 62.5 C/W)")
    print(f" driver: 2SC3357 class A, Ic=40 mA, Vce=6 V -> Pd=240 mW, dTj=15 C")
    print(" gain budget: Si5351 +8 dBm -> driver +17 dBm (G=9 dB) ->"
          " splitter -3.5 dB -> 2x final +27 dBm (G=13 dB each)")

    print("\n A2A depth: series-pass rail modulation, m = (Vmax-Vmin)/(Vmax+Vmin)")
    for depth in (0.70, 0.75, 0.80):
        ratio = (1 - depth) / (1 + depth)
        print(f"   m={depth*100:.0f}% -> Vmin/Vmax={ratio:.3f}"
              f" ({20*math.log10(max(ratio, 1e-6)):.1f} dB), audio power"
              f" {depth**2/2*p_car:.3f} W")

    print("\n" + "=" * 78)
    print("5. ANTENNAS")
    print("=" * 78)
    print(" telescopic whip, wire radius 3.5 mm, ground loss 3 ohm, coil Q 200")
    for h in (5, 6, 7, 8, 9, 10):
        c, xc, rr, l, lam = short_monopole(h, 3.55e6)
        r_loss = xc / 200
        r_gnd = 3.0
        eff = rr / (rr + r_loss + r_gnd)
        print(f" {h:2d} m vertical @3.55 MHz: C={c*1e12:.1f} pF  Xc={xc:.0f} ohm"
              f"  L={l*1e6:.2f} uH  Rr={rr:.2f} ohm  eff={eff*100:.0f}%"
              f"  ERP(4W)={4*eff:.2f} W")
    c1, _, _, l1, _ = short_monopole(7.9, 3.55e6)
    c2, _, _, l2, _ = short_monopole(8.1, 3.55e6)
    print(f"\n dL/dh near 8 m: {(l2-l1)/0.2*1e6:+.2f} uH per metre")
    c, xc, rr, l, lam = short_monopole(8.0, 3.55e6)
    r_tot = rr + xc / 200 + 3.0
    print(f" 8 m: R_total = {r_tot:.1f} ohm -> un-un ratio for 50 ohm ="
          f" {Z0/r_tot:.2f} (turns ratio {math.sqrt(Z0/r_tot):.2f}),"
          f" VSWR if unmatched = {(Z0/r_tot if Z0>r_tot else r_tot/Z0):.1f}")
    z_err = r_tot + 1j * (1e-6 * 2 * math.pi * 3.55e6)
    g = abs((z_err - Z0) / (z_err + Z0))
    print(f" residual reactance: 1 uH of coil error = {1e-6*2*math.pi*3.55e6:.0f} ohm"
          f" -> |gamma|={g:.2f}, VSWR={(1+g)/(1-g):.2f}")
    lam, half, half_s, q_s = dipole(144.7e6)
    print(f"\n 144 MHz: lambda={lam*1000:.0f} mm, half-wave={half*1000:.0f} mm,"
          f" shortened(k=0.95)={half_s*1000:.0f} mm, element={q_s*1000:.0f} mm")

    print("\n" + "=" * 78)
    print("6. FIELD STRENGTH vs DISTANCE (free space)")
    print("=" * 78)
    print("   E[uV/m] = sqrt(30*P_erp)/d ; ARDF 80m rx needs ~20-50 uV/m,")
    print("   a 2m rx with a 3-el yagi needs ~10-30 uV/m")
    for f, perp, name in ((144.7e6, 0.30, "144 MHz (carrier ERP 0.30 W)"),
                          (3.55e6, 1.34, "3.5 MHz (ERP 1.34 W)")):
        print(f"\n {name}")
        for d_km in (0.5, 1, 2, 5):
            e = math.sqrt(30 * perp) / (d_km * 1000)
            print(f"   d={d_km:4.1f} km  E={e*1e6:9.1f} uV/m"
                  f" ({20*math.log10(max(e*1e6,1e-9)):5.1f} dBuV/m)")

    print("\n" + "=" * 78)
    print("7. POWER BUDGET / BATTERY")
    print("=" * 78)
    blocks = {
        "3.5 MHz PA (4 W out, 55%)": 4.0 / 0.55,
        "  + TPS54331 loss (90%)": 4.0 / 0.55 * (1 / 0.90 - 1),
        "144 MHz PA (0.30 W carrier, 55%)": 0.30 / 0.55,
        "MCU + BLE + OLED": 0.30,
        "Si5351 + refs": 0.05,
        "LDO/buck losses (5 V/3.3 V)": 0.15,
    }
    for k, v in blocks.items():
        print(f"   {k:34s} {v:5.2f} W")
    pa35 = blocks["3.5 MHz PA (4 W out, 55%)"] + blocks["  + TPS54331 loss (90%)"]
    overhead = 0.30 + 0.05 + 0.15
    batt_wh = 12.0 * 7.0
    print(f"\n 3.5 MHz 功放支路自电池取电 {pa35:.2f} W；12 V 7 Ah SLA = {batt_wh:.0f} Wh；"
          f"3S2P 18650 = 75 Wh")
    cases = (
        ("3.5 MHz beacon (100%)", pa35 + overhead),
        ("3.5 MHz field (20% duty)", 0.2 * pa35 + overhead),
        ("144 MHz beacon (100%)", blocks["144 MHz PA (0.30 W carrier, 55%)"] + overhead),
    )
    for name, w in cases:
        print(f"   {name:26s} {w:5.2f} W -> {batt_wh/w:5.1f} h (84 Wh)"
              f" / {75/w:5.1f} h (75 Wh)")
    print("\n" + "=" * 78)
    print("8. TIME BASE")
    print("=" * 78)
    for ppm in (20, 40, 50):
        print(f"   +-{ppm} ppm over 6 h -> drift {6*3600*ppm*1e-6:.2f} s"
              f" (T3.3 allows 5 s)")


if __name__ == "__main__":
    main()
