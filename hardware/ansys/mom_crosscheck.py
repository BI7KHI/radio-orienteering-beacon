#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Thin-wire Method-of-Moments (Pocklington, pulse basis, Galerkin) cross-check for
  A) 8 m vertical whip over an infinite ground plane with a series loading coil
  B) 144 MHz half-wave horizontal dipole
Used because the AEDT 2025 R2 COM API could not create a bonded lumped port
(see ANSYS-SIM.md).  Reduced kernel, delta-gap feed, numpy quadrature.
"""
import numpy as np

C0 = 299792458.0
MU0 = 4e-7 * np.pi
ETA0 = 376.730313668
EPS0 = 1.0 / (MU0 * C0 * C0)


def wire_zmatrix(zc, dz, a, k):
    """Pocklington Galerkin matrix for collinear z-directed pulse segments.
    zc: segment centres, dz: segment length, a: wire radius."""
    N = len(zc)
    w, xq = np.polynomial.legendre.leggauss(7)

    def G(z, zp):
        R = np.sqrt((z - zp) ** 2 + a * a)
        return np.exp(-1j * k * R) / (4 * np.pi * R)

    def dGdz(z, zp):
        R = np.sqrt((z - zp) ** 2 + a * a)
        return -np.exp(-1j * k * R) * (1j * k * R + 1.0) * (z - zp) / (4 * np.pi * R ** 3)

    def seg_quad(f, z):
        """integral over one segment of f(z, zp) dzp"""
        zp = zc_seg + 0.5 * dz * xq
        return 0.5 * dz * np.sum(w * f(z, zp))

    Z = np.zeros((N, N), complex)
    for m in range(N):
        zm = zc[m]
        zl = zm - 0.5 * dz
        zr = zm + 0.5 * dz
        for n in range(N):
            zc_seg = zc[n]
            zp = zc_seg + 0.5 * dz * xq
            wseg = 0.5 * dz * w
            # k^2 * double integral of G  (Galerkin over both segments)
            Zg = 0.0
            for zt, wt in zip(zm + 0.5 * dz * xq, 0.5 * dz * w):
                Zg += wt * np.sum(wseg * G(zt, zp))
            # boundary derivative terms: integral over the trial segment of
            # [dG/dz(z=zr) - dG/dz(z=zl)] dzp
            Zd = np.sum(wseg * dGdz(zr, zp)) - np.sum(wseg * dGdz(zl, zp))
            Z[m, n] = Zd + k * k * Zg
    return Z


def solve_wire(L, a, f, zcoil=None, Zcoil=None, N=None):
    """Feed at the centre of a straight wire of length L along z (delta gap).
    Optionally add series impedance Zcoil at height(s) zcoil (list).
    Returns Zin (ohms)."""
    k = 2 * np.pi * f / C0
    lam = C0 / f
    if N is None:
        N = max(21, int(round(L / (lam / 60.0))))
        if N % 2 == 0:
            N += 1
    dz = L / N
    zc = -L / 2 + dz * (np.arange(N) + 0.5)
    A = wire_zmatrix(zc, dz, a, k)
    if zcoil is not None and Zcoil is not None:
        for zz in zcoil:
            idx = int(np.argmin(np.abs(zc - zz)))
            A[idx, idx] += Zcoil / dz * dz  # series lumped element in that segment
    m0 = N // 2
    rhs = np.zeros(N, complex)
    rhs[m0] = 1j * 2 * np.pi * f * EPS0 * 1.0  # 1 V delta gap
    I = np.linalg.solve(A, rhs)
    Zin = 1.0 / I[m0]
    return Zin


def monopole_z(Lwhip, a, f, hcoil=None, Lcoil=None, Rcoil=1.0):
    """Monopole over infinite PEC ground = half of the image dipole."""
    Zcoil = complex(Rcoil, 2 * np.pi * f * Lcoil) if Lcoil else None
    # image dipole: feed at centre, coil mirrored in both halves
    N = max(41, int(round(2 * Lwhip / ((C0 / f) / 40.0))))
    if N % 2:
        N += 1
    dz = (2 * Lwhip) / N
    zc = -Lwhip + dz * (np.arange(N) + 0.5)
    k = 2 * np.pi * f / C0
    A = wire_zmatrix(zc, dz, a, k)
    if Lcoil:
        for zz in (hcoil, -hcoil):
            idx = int(np.argmin(np.abs(zc - zz)))
            A[idx, idx] += Zcoil
    m0 = N // 2
    rhs = np.zeros(N, complex)
    rhs[m0] = 1j * 2 * np.pi * f * EPS0
    I = np.linalg.solve(A, rhs)
    Zdip = 1.0 / I[m0]
    return Zdip / 2.0


def vswr(z, z0=50.0):
    s = (z - z0) / (z + z0)
    r = abs(s)
    if r >= 1.0:
        return 1e9
    return (1 + r) / (1 - r)


def s11db(z, z0=50.0):
    s = (z - z0) / (z + z0)
    return 20 * np.log10(max(abs(s), 1e-9))


# ---------------- sanity checks ----------------
print("=== MoM sanity checks ===")
z = solve_wire(2.073 / 2, 0.002, 144.7e6)          # half-wave dipole
print("half-wave dipole (l=lam/2, a=2mm): Zin = %.2f %+.2fj ohm" % (z.real, z.imag))
z = solve_wire(16.0, 0.002, 3.55e6)                # 16 m dipole (8 m monopole image)
print("16 m image dipole @3.55MHz: Zin = %.2f %+.2fj  -> monopole %.2f %+.2fj" %
      (z.real, z.imag, z.real / 2, z.imag / 2))

# ---------------- A) 3.5 MHz whip ----------------
print("\n=== A) 8 m whip, 2 mm radius, loading coil at h=1.0 m (above feed) ===")
f35 = 3.55e6
print("%8s %12s %12s %8s" % ("L[uH]", "R[ohm]", "X[ohm]", "VSWR50"))
res = {}
for LuH in [10, 15, 20, 25, 30, 33.5, 35, 37, 39, 41, 45]:
    zz = monopole_z(8.0, 0.002, f35, hcoil=1.0, Lcoil=LuH * 1e-6, Rcoil=1.0)
    res[LuH] = zz
    print("%8.1f %12.3f %12.1f %8.2f" % (LuH, zz.real, zz.imag, vswr(zz)))

# resonant L by bisection on Im(Zin)
lo, hi = 10.0, 60.0
for _ in range(40):
    mid = 0.5 * (lo + hi)
    zm = monopole_z(8.0, 0.002, f35, hcoil=1.0, Lcoil=mid * 1e-6)
    if zm.imag > 0:
        hi = mid
    else:
        lo = mid
Lres = 0.5 * (lo + hi)
zres = monopole_z(8.0, 0.002, f35, hcoil=1.0, Lcoil=Lres * 1e-6)
print("\nRESONANT L (coil at h=1.0 m, feed at base) = %.2f uH" % Lres)
print("  Zin = %.2f %+.2fj ohm, VSWR50 = %.2f" % (zres.real, zres.imag, vswr(zres)))

print("\n--- impedance at the 3 rule frequencies, L = %.2f uH ---" % Lres)
for f in (3.51e6, 3.55e6, 3.60e6):
    zz = monopole_z(8.0, 0.002, f, hcoil=1.0, Lcoil=Lres * 1e-6)
    print("  f=%.2f MHz  Zin=%.2f %+.2fj  |S11|=%.1f dB  VSWR50=%.2f  VSWR12.5(un-un)=%.2f"
          % (f / 1e6, zz.real, zz.imag, s11db(zz), vswr(zz), vswr(zz, 12.5)))

print("\n--- base-loaded comparison (coil at feed, h=0) ---")
for LuH in [30, 33.5, 36, 39]:
    zz = monopole_z(8.0, 0.002, f35, hcoil=0.05, Lcoil=LuH * 1e-6)
    print("  L=%.1f uH  Zin=%.2f %+.2fj" % (LuH, zz.real, zz.imag))
lo, hi = 10.0, 60.0
for _ in range(40):
    mid = 0.5 * (lo + hi)
    zm = monopole_z(8.0, 0.002, f35, hcoil=0.05, Lcoil=mid * 1e-6)
    if zm.imag > 0:
        hi = mid
    else:
        lo = mid
print("  base-loaded resonant L = %.2f uH" % (0.5 * (lo + hi)))

# ---------------- B) 144 MHz dipole ----------------
print("\n=== B) 144 MHz horizontal dipole, 2 mm radius, 5 mm gap ===")
print("%8s %8s %10s %10s %8s %8s" % ("Ltot[m]", "f[MHz]", "R[ohm]", "X[ohm]", "VSWR", "|S11|dB"))
for Ltot in (0.99, 0.95, 0.97, 0.98, 1.00):
    for f in (144.5e6, 144.7e6, 144.9e6):
        zz = solve_wire(Ltot, 0.002, f)
        print("%8.3f %8.1f %10.2f %10.1f %8.2f %8.2f"
              % (Ltot, f / 1e6, zz.real, zz.imag, vswr(zz), s11db(zz)))

# resonant length at 144.7 MHz
lo, hi = 0.90, 1.02
for _ in range(40):
    mid = 0.5 * (lo + hi)
    zm = solve_wire(mid, 0.002, 144.7e6)
    if zm.imag > 0:
        hi = mid
    else:
        lo = mid
Lres144 = 0.5 * (lo + hi)
zr = solve_wire(Lres144, 0.002, 144.7e6)
print("\nResonant total length @144.7 MHz = %.4f m (%.4f lambda), Zin = %.1f %+.1fj, VSWR50 = %.2f"
      % (Lres144, Lres144 / (C0 / 144.7e6), zr.real, zr.imag, vswr(zr)))
print("Free-space half wavelength = %.4f m ; shortening = %.1f %%"
      % (C0 / 144.7e6 / 2, 100 * (1 - Lres144 / (C0 / 144.7e6 / 2))))
