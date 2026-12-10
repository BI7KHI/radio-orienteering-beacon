#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Analytic engineering values: induced-EMF dipole + loaded-monopole transmission-line model."""
import math

C0 = 299792458.0
ETA = 376.730313668


def si(x):
    """Sine integral via series/quadrature."""
    if x == 0:
        return 0.0
    # numerical integration with Simpson, fine grid
    n = 20000
    h = x / n
    s = 0.0
    for i in range(n + 1):
        t = i * h
        w = 1 if i in (0, n) else (4 if i % 2 else 2)
        f = 1.0 if t == 0 else math.sin(t) / t
        s += w * f
    return s * h / 3.0


def ci(x):
    """Cosine integral (Ci(x) = gamma + ln x + int_0^x (cos t -1)/t dt)."""
    if x <= 0:
        return -1e9
    n = 20000
    h = x / n
    s = 0.0
    for i in range(n + 1):
        t = i * h
        w = 1 if i in (0, n) else (4 if i % 2 else 2)
        f = -0.5 if t == 0 else (math.cos(t) - 1.0) / t
        s += w * f
    return 0.5772156649 + math.log(x) + s * h / 3.0


def dipole_induced_emf(L, f):
    """Induced-EMF method, sinusoidal current, thin dipole (Balanis)."""
    k = 2 * math.pi * f / C0
    kl = k * L
    Rr = (ETA / (2 * math.pi)) * (
        0.5772156649 + math.log(kl) - ci(kl)
        + 0.5 * math.sin(kl) * (si(2 * kl) - 2 * si(kl))
        + 0.5 * math.cos(kl) * (0.5772156649 + math.log(kl / 2) + ci(2 * kl) - 2 * ci(kl)))
    Xin = (ETA / (4 * math.pi)) * (
        2 * si(kl) + math.cos(kl) * (2 * si(kl) - si(2 * kl))
        - math.sin(kl) * (2 * ci(kl) - ci(2 * kl)))
    return complex(Rr, Xin)


def vswr(z, z0=50.0):
    r = abs((z - z0) / (z + z0))
    return 1e9 if r >= 1 else (1 + r) / (1 - r)


def s11db(z, z0=50.0):
    return 20 * math.log10(max(abs((z - z0) / (z + z0)), 1e-9))


print("=== B) 144 MHz dipole - induced-EMF (sinusoidal current) ===")
print("%8s %8s %9s %9s %8s %8s" % ("Ltot", "f[MHz]", "R[ohm]", "X[ohm]", "VSWR50", "|S11|dB"))
for L in (0.95, 0.97, 0.99, 1.00):
    for f in (144.5e6, 144.7e6, 144.9e6):
        z = dipole_induced_emf(L, f)
        print("%8.3f %8.1f %9.1f %9.1f %8.2f %8.2f" % (L, f / 1e6, z.real, z.imag, vswr(z), s11db(z)))
lam = C0 / 144.7e6
print("free-space half-wave = %.4f m" % (lam / 2))

# --- thin-dipole resonant-length shortening (Schelkunoff-type) ---
a = 0.002
for L in (0.95, 0.97, 0.99, 1.00):
    print("  L=%.3f m -> L/lam=%.4f, ln(L/2a)=%.2f" % (L, L / lam, math.log(L / (2 * a))))
short = 0.225 / (math.log(0.99 / (2 * a)))
print("  resonant length estimate: 0.5*lam*(1-%.4f) = %.4f m  (shortening %.1f%%)"
      % (short, 0.5 * lam * (1 - short), 100 * short))

print("\n=== A) 3.5 MHz 8 m monopole over ground ===")
lam35 = C0 / 3.55e6
print("lambda = %.2f m ; h/lambda = %.4f" % (lam35, 8.0 / lam35))
# design-document analytic values (base loading, 8 m)
Ceq = 59.9e-12
Xc = 1 / (2 * math.pi * 3.55e6 * Ceq)
Lbase = Xc / (2 * math.pi * 3.55e6)
print("C_eq(8 m) = %.1f pF -> Xc = %.0f ohm -> L_base = %.2f uH" % (Ceq * 1e12, Xc, Lbase * 1e6))

# transmission-line stand-in calibrated so the unloaded 8 m whip gives 59.9 pF
Z0 = Xc / (1.0 / math.tan(2 * math.pi * 8.0 / lam35))
print("TL substitute Z0 = %.0f ohm (calibrated to C_eq)" % Z0)

def z_in_loaded(h1, L, f):
    """monopole, series coil at height h1 above feed, TL model; h=8 m"""
    beta = 2 * math.pi / (C0 / f)
    h2 = 8.0 - h1
    Zu = -1j * Z0 / math.tan(beta * h2)
    ZL = 1j * 2 * math.pi * f * L + Zu
    return Z0 * (ZL + 1j * Z0 * math.tan(beta * h1)) / (Z0 + 1j * ZL * math.tan(beta * h1))

for h1 in (0.0, 1.0, 1.3):
    lo, hi = 1e-8, 200e-6
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if z_in_loaded(h1, mid, 3.55e6).imag > 0:
            hi = mid
        else:
            lo = mid
    Lr = 0.5 * (lo + hi)
    print("\ncoil at h1=%.1f m above feed: resonant L = %.1f uH" % (h1, Lr * 1e6))
    if h1 == 1.0:
        for f in (3.51e6, 3.55e6, 3.60e6):
            z = z_in_loaded(h1, Lr, f)
            print("   f=%.2f MHz  Zin = %.1f %+.0fj  |S11|50=%.1f dB  VSWR50=%.1f"
                  % (f / 1e6, z.real, z.imag, s11db(z), vswr(z)))

# tuned monopole total resistance / efficiency with coil loss
Rr = 3.54
Rcoil = 1.0
Rgnd = 3.0
eta = Rr / (Rr + Rcoil + Rgnd)
print("\n8 m whip efficiency estimate = 3.54/(3.54+1.0+3.0) = %.1f %%" % (100 * eta))
print("R_total = %.1f ohm -> optimum un-un ratio = %.2f : 1 (50/10.3 = %.2f)"
      % (Rr + Rcoil + Rgnd, (Rr + Rcoil + Rgnd) / 12.5 if False else 50 / (Rr + Rcoil + Rgnd),
         50 / (Rr + Rcoil + Rgnd)))
print("VSWR(50 ohm, no un-un) = %.1f" % vswr(Rr + Rcoil + Rgnd))
