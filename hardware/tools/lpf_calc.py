#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lpf_calc.py -- ARDF 信标发射机 射频链计算书（可复算）

覆盖：
  1. 3.5 MHz 输出低通（P5_PA_3V5）：理想 Chebyshev 7 阶原型 vs BOM 实际值
  2. 3.5 MHz 功放匹配（Ropt、漏极电流、效率、L 匹配、并联谐振）
  3. 144 MHz 输出/预滤低通（P6_PA_144）+ 驱动/末级偏置 + A2A 调幅环路

元件值来源（不做猜测）：
  hardware/bom/ARDF-Beacon-HW_BOM.csv   （LCEDA 由原理图导出，UTF-16/TAB）
  hardware/docs/_work/_nets_round1.json （网表：节点归属）
  元件值与网络名逐条对应见 RF-CALC.md 第 0 节。

运行：
  python hardware/tools/lpf_calc.py
依赖：仅 Python 3 标准库（math / cmath）。
"""

import math
import cmath

# ----------------------------------------------------------------------------
# 基础工具：ABCD 矩阵 / S 参数 / 二端口加工
# ----------------------------------------------------------------------------


def mmul(A, B):
    return [[A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
            [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]]]


def abcd_series(z):
    z = complex(z)
    return [[1 + 0j, z], [0j, 1 + 0j]]


def abcd_shunt(y):
    y = complex(y)
    return [[1 + 0j, 0j], [y, 1 + 0j]]


def abcd_from_ladder(elems, f):
    """elems: [(kind, value, Q)]，kind:
         'L'  串联电感        'C'  并联电容（低通梯形标准元件）
         'Cser' 串联电容      'Lsh' 并联电感
    返回 ABCD 矩阵；Q=math.inf 表示理想无损。"""
    w = 2 * math.pi * f
    M = [[1 + 0j, 0j], [0j, 1 + 0j]]
    for kind, val, Q in elems:
        if kind == 'L':                    # 串联电感
            z = 1j * w * val
            if Q is not None and math.isfinite(Q):
                z += w * val / Q           # 串联损耗 r = wL/Q
            M = mmul(M, abcd_series(z))
        elif kind == 'C':                  # 并联电容
            M = mmul(M, abcd_shunt(1j * w * val))
        elif kind == 'Cser':               # 串联电容（耦合）
            z = 1 / (1j * w * val)
            if Q is not None and math.isfinite(Q):
                z += 1.0 / (w * val * Q)   # 串联 ESR
            M = mmul(M, abcd_series(z))
        elif kind == 'Lsh':                # 并联电感
            z = 1j * w * val
            if Q is not None and math.isfinite(Q):
                z += w * val / Q
            M = mmul(M, abcd_shunt(1 / z))
        else:
            raise ValueError(kind)
    return M


def s_from_abcd(M, z0):
    A, B, C, D = M[0][0], M[0][1], M[1][0], M[1][1]
    den = A + B / z0 + C * z0 + D
    s21 = 2.0 / den
    s11 = (A + B / z0 - C * z0 - D) / den
    return s11, s21


def zin_from_abcd(M, zl):
    A, B, C, D = M[0][0], M[0][1], M[1][0], M[1][1]
    return (A * zl + B) / (C * zl + D)


def zout_from_abcd(M, zs):
    A, B, C, D = M[0][0], M[0][1], M[1][0], M[1][1]
    return (D * zs + B) / (C * zs + A)


def vswr(z, z0=50.0):
    g = abs((z - z0) / (z + z0))
    return (1 + g) / (1 - g) if g < 1 else 999.0


def db(x):
    return 20 * math.log10(abs(x)) if abs(x) > 0 else -999.0


def cheb_g(n, ripple_db):
    """Chebyshev 原型 g1..gn（双端接、n 阶）。"""
    beta = math.log(1 / math.tanh(ripple_db / 17.37))
    gam = math.sinh(beta / (2 * n))
    a = [math.sin((2 * k - 1) * math.pi / (2 * n)) for k in range(1, n + 1)]
    b = [gam * gam + math.sin(k * math.pi / n) ** 2 for k in range(1, n + 1)]
    g = [0.0] * (n + 1)
    g[1] = 2 * a[0] / gam
    for k in range(2, n + 1):
        g[k] = 4 * a[k - 2] * a[k - 1] / (b[k - 2] * g[k - 1])
    g[0] = 1.0
    return g


def lpf_values(g, fc, z0, kind='LC'):
    """7 阶 L-C-L-C-L-C-L 梯形元件值。返回 [(kind,val)]。"""
    wc = 2 * math.pi * fc
    out = []
    for idx, gk in enumerate(g[1:], start=1):
        if idx % 2 == 1:            # 串联电感
            out.append(('L', gk * z0 / wc))
        else:                        # 并联电容
            out.append(('C', gk / (wc * z0)))
    return out


def f3db_of(elems, z0=50.0, fmax=1e7, fmin=1e5):
    lo, hi = fmin, fmax
    for _ in range(80):
        mid = (lo + hi) / 2
        _, s21 = s_from_abcd(abcd_from_ladder(elems, mid), z0)
        if db(s21) > -3.0103:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ----------------------------------------------------------------------------
# 0. 本机实际值（BOM 导出）
# ----------------------------------------------------------------------------

# ---- 3.5 MHz P5_PA_3V5 ------------------------------------------------------
# 漏极谐振/偏置：L5 = 10uH (TNR6045S-100MTF)，C26 = 220pF (C0603C221J5GAC7867)
P5_L5, P5_C26 = 10e-6, 220e-12
# L 匹配（18Ω -> 50Ω）：L6 = 1uH (SWPA6045S1R0MT)，C28 = 1.2nF (CL10B122KB8NNNC)
P5_L6, P5_C28 = 1e-6, 1.2e-9
# 7 阶低通本体
P5_L12, P5_L3, P5_L7, P5_L4 = 2.2e-6, 4.7e-6, 4.7e-6, 2.2e-6
P5_C29, P5_C13, P5_C14 = 1.1e-9, 1.2e-9, 1.1e-9
Q_L_POWER = 50.0     # 6045 功率电感在 3.5 MHz 的估计 Q（±，见灵敏度表）
Q_C = 1000.0

# ---- 144 MHz P6_PA_144 ------------------------------------------------------
# 输出低通：L8/L11 = 56nH (LQW18AN56NJ00D)，L9/L10 = 100nH (LQW18ANR10G00D)
#           C39/C41 = 27pF (0603C0G270J500NT)，C40 = 30pF (CSA0603C0G300J500JT)
P6_L8, P6_L11 = 56e-9, 56e-9
P6_L9, P6_L10 = 100e-9, 100e-9
P6_C39, P6_C40, P6_C41 = 27e-12, 30e-12, 27e-12
Q_L_144 = 50.0

OUT = []
def say(s=""):
    OUT.append(s)
    print(s)


def hdr(t):
    say()
    say("=" * 78)
    say(t)
    say("=" * 78)


# ============================================================================
# 1. 3.5 MHz 输出低通
# ============================================================================
def section_3v5():
    hdr("1. 3.5 MHz 输出低通（P5_PA_3V5）")
    fc_design = 4.0e6
    ripple = 0.1

    say("1.1 理想设计：Chebyshev 7 阶，0.1 dB 纹波，fc = %.3f MHz，Z0 = 50 Ω" % (fc_design / 1e6))
    g = cheb_g(7, ripple)
    say("   原型 g1..g7 = " + ", ".join("%.4f" % x for x in g[1:]))
    ideal = lpf_values(g, fc_design, 50.0)
    names = ["L1(串)", "C2(并)", "L3(串)", "C4(并)", "L5(串)", "C6(并)", "L7(串)"]
    say("   %-8s %-14s %-14s" % ("元件", "理想值", "BOM 实际值"))
    actual_core = [P5_L12, P5_C29, P5_L3, P5_C13, P5_L7, P5_C14, P5_L4]
    for nm, (k, v), av in zip(names, ideal, actual_core):
        unit = "µH" if k == 'L' else "pF"
        vv = v * 1e6 if k == 'L' else v * 1e12
        avv = av * 1e6 if k == 'L' else av * 1e12
        say("   %-8s %10.3f %-4s %10.3f %-4s  偏差 %+6.2f%%" %
            (nm, vv, unit, avv, unit, 100 * (av / v - 1)))
    # 设计截止频率随实际值缩放
    k_scale = math.sqrt((P5_L3 / ideal[2][1]) * (P5_C13 / ideal[3][1]))
    say("   元件几何平均缩放 = %.4f（粗略等效 fc ≈ %.2f MHz；以 1.3 节仿真 -3dB 点为准）"
        % (k_scale, fc_design / k_scale / 1e6))

    say()
    say("1.2 实际梯形（网络名取自 _nets_round1.json）")
    say("   PA_DRAIN --[L5 10µH 到 PA_FEED/RF地]--[C26 220pF 到 GND]")
    say("            --L6 1µH--LPF1--C28 1.2nF--L12 2.2µH--LPF2--C29 1.1nF")
    say("            --L3 4.7µH--LPF3--C13 1.2nF--L7 4.7µH--LPF4--C14 1.1nF")
    say("            --L4 2.2µH--RF_OUT--J5")

    # --- 1.3 滤波器本体（LPF1 起，7 阶，50/50）---
    core = [('L', P5_L12, Q_L_POWER), ('C', P5_C29, Q_C),
            ('L', P5_L3, Q_L_POWER),  ('C', P5_C13, Q_C),
            ('L', P5_L7, Q_L_POWER),  ('C', P5_C14, Q_C),
            ('L', P5_L4, Q_L_POWER)]
    core_ideal = [(k, v, math.inf) for k, v in ideal]

    say()
    say("1.3 滤波器本体（7 阶，端口 LPF1/RF_OUT，Z0=50Ω，L_Q=%.0f）" % Q_L_POWER)
    say("   注：损耗型网络在高阻带 |S11|→1，VSWR 无工程意义，故只列通带 VSWR。")
    say("   %-10s %10s %10s %10s %10s %10s" % ("f/MHz", "|S21|dB", "|S11|dB", "VSWR", "理想IL/dB", "理想VSWR"))
    for f in [3.500, 3.510, 3.550, 3.600, 3.700, 4.000, 4.200, 4.500, 5.000,
              7.020, 10.530, 14.040]:
        s11, s21 = s_from_abcd(abcd_from_ladder(core, f * 1e6), 50.0)
        zi = zin_from_abcd(abcd_from_ladder(core, f * 1e6), 50.0)
        _, s21i = s_from_abcd(abcd_from_ladder(core_ideal, f * 1e6), 50.0)
        s11i, _ = s_from_abcd(abcd_from_ladder(core_ideal, f * 1e6), 50.0)
        zii = zin_from_abcd(abcd_from_ladder(core_ideal, f * 1e6), 50.0)
        vs = "%10.3f" % vswr(zi) if f <= 5.0 else "         —"
        vsi = "%10.3f" % vswr(zii) if f <= 5.0 else "         —"
        say("   %-10.3f %10.3f %10.3f %s %10.3f %s" %
            (f, db(s21), db(s11), vs, db(s21i), vsi))
    f3_actual = f3db_of(core)
    f3_ideal = f3db_of(core_ideal)
    say("   实际 -3dB 截止 = %.3f MHz；理想 = %.3f MHz" % (f3_actual / 1e6, f3_ideal / 1e6))

    # 通带内最坏 VSWR
    worst = (0, 0)
    for i in range(0, 401):
        f = 3.510 + (3.600 - 3.510) * i / 400
        zi = zin_from_abcd(abcd_from_ladder(core, f * 1e6), 50.0)
        v = vswr(zi)
        if v > worst[0]:
            worst = (v, f)
    say("   通带 3.51–3.60 MHz 内最坏 VSWR = %.3f @ %.3f MHz" % (worst[0], worst[1]))

    # --- 1.4 整链（PA_DRAIN -> RF_OUT）50Ω 口径 ---
    chain = [('Lsh', P5_L5, Q_L_POWER), ('C', P5_C26, Q_C),
             ('L', P5_L6, Q_L_POWER),  ('C', P5_C28, Q_C)] + core
    say()
    say("1.4 整链 PA_DRAIN→RF_OUT（含漏极扼流 L5、并联谐振 C26、L 匹配 L6/C28）")
    say("   注意：这里两个端口都按 50Ω 归一，而 L 匹配是按 18Ω 源设计的，故 S11/VSWR 差属预期；")
    say("        实际工作口径见 1.5。")
    say("   %-10s %10s %10s %12s" % ("f/MHz", "|S21|dB", "|S11|dB", "Zin/Ω"))
    for f in [3.510, 3.550, 3.600, 7.020, 10.530]:
        M = abcd_from_ladder(chain, f * 1e6)
        s11, s21 = s_from_abcd(M, 50.0)
        zi = zin_from_abcd(M, 50.0)
        say("   %-10.3f %10.3f %10.3f %12.2f%+8.2fj" % (f, db(s21), db(s11), zi.real, zi.imag))

    # --- 1.5 按功放实际源阻抗 18Ω 驱动 ---
    say()
    say("1.5 功放口径：源阻抗 Ropt=18Ω、负载 50Ω（含 L 匹配）")
    say("   %-8s %9s %14s %14s %10s %10s" %
        ("f/MHz", "增益/dB", "ZinPA/Ω", "Zout/Ω", "VSWR@18Ω", "失配损耗/dB"))
    for f in [3.510, 3.550, 3.600]:
        M = abcd_from_ladder(chain, f * 1e6)
        zin = zin_from_abcd(M, 50.0)
        zout = zout_from_abcd(M, 18.0)
        # 换能增益：18Ω 源 -> 网络 -> 50Ω 负载
        vs = 1.0
        i1 = vs / (18.0 + zin)
        v1 = vs - i1 * 18.0
        A, B = M[0][0], M[0][1]
        v2 = v1 / (A + B / 50.0)
        pl = abs(v2) ** 2 / (2 * 50.0)
        pav = abs(vs) ** 2 / (8 * 18.0)
        gt = db((pl / pav) ** 0.5)
        g18 = abs((zin - 18.0) / (zin + 18.0))
        ml = -10 * math.log10(1 - g18 ** 2) if g18 < 1 else 99
        say("   %-8.3f %9.3f %14.2f%+8.2fj %12.2f%+8.2fj %10.3f %10.3f" %
            (f, gt, zin.real, zin.imag, zout.real, zout.imag, vswr(zin, 18.0), ml))
    say("   -> 18Ω 源看到的 VSWR ≤ 1.16，输出口对 50Ω 的 VSWR ≈ 1.18，L 匹配有效。")
    say("   -> 整链（含滤波器）从 18Ω 源到 50Ω 负载的换能增益 = -0.85…-0.94 dB。")

    # --- 1.6 电感 Q 灵敏度 ---
    say()
    say("1.6 插损对电感 Q 的灵敏度（3.55 MHz、7.02 MHz）")
    say("   %-8s %12s %12s %12s" % ("Q_L", "IL@3.55dB", "Att@7.02dB", "Att@10.53dB"))
    for q in [20, 30, 50, 100, math.inf]:
        c = [(k, v, (q if k == 'L' else Q_C)) for k, v, _ in core]
        _, s21a = s_from_abcd(abcd_from_ladder(c, 3.55e6), 50.0)
        _, s21b = s_from_abcd(abcd_from_ladder(c, 7.02e6), 50.0)
        _, s21c = s_from_abcd(abcd_from_ladder(c, 10.53e6), 50.0)
        say("   %-8s %12.3f %12.3f %12.3f" %
            ("inf" if math.isinf(q) else "%d" % q, db(s21a), -db(s21b), -db(s21c)))

    # --- 1.7 修正建议：在 E12/E24 里搜一组使通带 VSWR 最小 ---
    say()
    say("1.7 E 系列取值对比（损耗取 L_Q=50）：现 BOM  vs  E24 最优化取值")
    say("   现 BOM： L1=L7=2.2µH  C2=C6=1.1nF  L3=L5=4.7µH  C4=1.2nF")
    say("   E24 优化：L1=L7=2.2µH  C2=C6=1.2nF  L3=L5=3.9µH  C4=1.5nF")
    say("   %-12s %10s %10s %10s %10s %10s" %
        ("方案", "IL@3.51", "IL@3.55", "IL@3.60", "7.02抑制", "最坏VSWR"))
    for nm, l1, l3, c2, c4 in [("现 BOM", 2.2e-6, 4.7e-6, 1.1e-9, 1.2e-9),
                                ("E24 优化", 2.2e-6, 3.9e-6, 1.2e-9, 1.5e-9)]:
        cand = [('L', l1, Q_L_POWER), ('C', c2, Q_C), ('L', l3, Q_L_POWER),
                ('C', c4, Q_C), ('L', l3, Q_L_POWER), ('C', c2, Q_C), ('L', l1, Q_L_POWER)]
        vals = []
        for f in [3.51e6, 3.55e6, 3.60e6, 7.02e6]:
            _, s21 = s_from_abcd(abcd_from_ladder(cand, f), 50.0)
            vals.append(-db(s21))
        wv = max(vswr(zin_from_abcd(abcd_from_ladder(cand, 3.510e6 + 0.09e6 * i / 40), 50.0))
                 for i in range(41))
        say("   %-12s %10.3f %10.3f %10.3f %10.1f %10.3f" %
            (nm, vals[0], vals[1], vals[2], vals[3], wv))
    say("   结论：E24 优化只多换来 0.03 dB / 0.10 VSWR，不值得改 BOM；")
    say("         真正的瓶颈是电感 Q（见 1.6），不是取值偏差。")


# ============================================================================
# 2. 3.5 MHz 功放匹配
# ============================================================================
def section_pa35():
    hdr("2. 3.5 MHz 功放：Ropt / 漏极电流 / 效率 / 匹配网络")
    say("2.1 Ropt = Vdd²/(2P)（B 类/C 类电压利用系数 1 的理想值）")
    say("   %-8s %-8s %12s %12s %12s %12s" %
        ("Vdd/V", "P/W", "Ropt/Ω", "Pdc/W", "Idc/mA", "Pdiss/W"))
    for vdd in [6, 9, 12]:
        for p in [1.0, 5.0]:
            ropt = vdd ** 2 / (2 * p)
            for eta in [0.55]:
                pdc = p / eta
                idc = pdc / vdd
                say("   %-8.1f %-8.1f %12.2f %12.3f %12.1f %12.3f" %
                    (vdd, p, ropt, pdc, idc * 1e3, pdc - p))
    say()
    say("   设计点（P ∝ Vdd² 曲线，Ropt 恒定 18Ω）：")
    say("     Vdd 6.0V -> 1.00W，Vdd 8.49V -> 2.00W，Vdd 12.0V -> 4.00W；12V/5W 时 Ropt=14.4Ω")
    say("   12V/4W 工作点：Pout=4W，η=55%，Pdc=7.273W，Idc=606mA；C 类 180° 导通时 Ipk=π·Idc=1.90A")

    say()
    say("2.2 漏极并联谐振（L5=10µH，C26=220pF）")
    l, c = P5_L5, P5_C26
    f0 = 1 / (2 * math.pi * math.sqrt(l * c))
    say("   f0 = 1/(2π√(LC)) = 1/(2π√(10µH×220pF)) = %.3f MHz" % (f0 / 1e6))
    say("   设计书 Hardware-Solution §4.3 写 9.68µH + 238pF -> %.3f MHz（也不在 3.55 MHz）"
        % (1 / (2 * math.pi * math.sqrt(9.68e-6 * 238e-12)) / 1e6))
    f = 3.55e6
    w = 2 * math.pi * f
    yl = 1 / (1j * w * l)
    yc = 1j * w * c
    zt = 1 / (yl + yc)
    say("   3.55 MHz 处并联阻抗 Zt = %.0f%+.0fj Ω（呈容性，等效 %.0f pF）"
        % (zt.real, zt.imag, -1e12 / (w * zt.imag) if zt.imag else 0))
    say("   要使 L5||C26 谐振于 3.55 MHz：C=%.1f pF 或 L=%.2f µH"
        % (1 / (w * w * l) * 1e12, 1 / (w * w * c) * 1e6))

    say()
    say("2.3 L 型匹配 Ropt=18Ω -> 50Ω（L6=1µH 串，C28=1.2nF 并）")
    for rl in [14.4, 18.0, 50.0, 72.0]:
        pass
    q = math.sqrt(50.0 / 18.0 - 1)
    xs = q * 18.0
    xp = 50.0 / q
    say("   Q = √(50/18−1) = %.4f；Xs = Q·18 = %.2f Ω；Xp = 50/Q = %.2f Ω" % (q, xs, xp))
    say("   L = Xs/(2πf) = %.2f µH（BOM 1µH，偏差 %+.1f%%）"
        % (xs / (2 * math.pi * f) * 1e6, 100 * (1e-6 / (xs / (2 * math.pi * f)) - 1)))
    say("   C = 1/(2πf·Xp) = %.0f pF（BOM 1.2nF，偏差 %+.1f%%）"
        % (1 / (2 * math.pi * f * xp) * 1e12, 100 * (1.2e-9 / (1 / (2 * math.pi * f * xp)) - 1)))
    say("   其它 Ropt 需要的 L/C：")
    say("   %-10s %10s %10s %10s %10s" % ("Ropt/Ω", "Q", "Xs/Ω", "L/µH", "C/pF"))
    for rl in [14.4, 18.0, 25.0, 50.0, 72.0]:
        if rl < 50:
            qq = math.sqrt(50.0 / rl - 1)
            xss = qq * rl
            xpp = 50.0 / qq
        elif rl == 50:
            qq, xss, xpp = 0, 0, 1e9
        else:
            qq = math.sqrt(rl / 50.0 - 1)
            xss = qq * 50.0
            xpp = rl / qq if qq else 1e9
        say("   %-10.2f %10.4f %10.2f %10.3f %10.1f" %
            (rl, qq, xss, xss / (2 * math.pi * f) * 1e6,
             (1 / (2 * math.pi * f * xpp) * 1e12) if xpp < 1e8 else 0))

    say()
    say("2.4 栅极驱动（UCC27517, VDD=12V）")
    qg = 5.6e-9
    say("   IRF510 Qg ≈ %.1f nC；驱动峰值电流 @ 3.55MHz = Qg·f = %.1f mA" % (qg * 1e9, qg * f * 1e3))


# ============================================================================
# 3. 144 MHz
# ============================================================================
def section_144():
    hdr("3. 144 MHz（P6_PA_144）")
    fc_design = 160.0e6
    ripple = 0.1
    g = cheb_g(7, ripple)
    ideal = lpf_values(g, fc_design, 50.0)
    say("3.1 7 阶 Chebyshev（0.1dB）理想值（fc=160MHz, 50Ω） vs BOM")
    names = ["L1(串)", "C2(并)", "L3(串)", "C4(并)", "L5(串)", "C6(并)", "L7(串)"]
    actual = [P6_L8, P6_C39, P6_L9, P6_C40, P6_L10, P6_C41, P6_L11]
    for nm, (k, v), av in zip(names, ideal, actual):
        if k == 'L':
            say("   %-8s %9.2f nH  %9.2f nH   偏差 %+6.2f%%" % (nm, v * 1e9, av * 1e9, 100 * (av / v - 1)))
        else:
            say("   %-8s %9.2f pF  %9.2f pF   偏差 %+6.2f%%" % (nm, v * 1e12, av * 1e12, 100 * (av / v - 1)))

    core = [('L', P6_L8, Q_L_144), ('C', P6_C39, Q_C),
            ('L', P6_L9, Q_L_144), ('C', P6_C40, Q_C),
            ('L', P6_L10, Q_L_144), ('C', P6_C41, Q_C), ('L', P6_L11, Q_L_144)]
    core_ideal = [(k, v, math.inf) for k, v in ideal]
    say()
    say("3.2 输出低通 S 参数（L_Q=%.0f）" % Q_L_144)
    say("   %-12s %10s %10s %10s %10s" % ("f/MHz", "|S21|dB", "|S11|dB", "VSWR", "理想|S21|"))
    for ff in [130, 144.500, 144.700, 144.900, 160, 168, 200, 289.8, 434.7, 500]:
        f = ff * 1e6
        s11, s21 = s_from_abcd(abcd_from_ladder(core, f), 50.0)
        zi = zin_from_abcd(abcd_from_ladder(core, f), 50.0)
        _, s21i = s_from_abcd(abcd_from_ladder(core_ideal, f), 50.0)
        vs = "%10.3f" % vswr(zi) if ff < 200 else "         —"
        say("   %-12.3f %10.3f %10.3f %s %10.3f" % (ff, db(s21), db(s11), vs, db(s21i)))
    say("   实际 -3dB = %.2f MHz（理想 %.2f MHz）"
        % (f3db_of(core, fmin=100e6, fmax=600e6) / 1e6,
           f3db_of(core_ideal, fmin=100e6, fmax=600e6) / 1e6))
    worst = (0, 0)
    for i in range(0, 201):
        ff = 144.500 + 0.400 * i / 200
        zi = zin_from_abcd(abcd_from_ladder(core, ff * 1e6), 50.0)
        if vswr(zi) > worst[0]:
            worst = (vswr(zi), ff)
    say("   通带 144.5–144.9 MHz 最坏 VSWR = %.3f @ %.3f MHz" % worst)
    say("   预滤（L13–L16/C30–C32）BOM 值与输出低通完全相同，故 S 参数相同。")

    # ---- 驱动级 ----
    say()
    say("3.3 驱动级 Q3 (2SC3357, A 类) 偏置")
    r17, r18, r19, r20 = 10e3, 2.2e3, 150.0, 36.0
    vb = 12.0 * r18 / (r17 + r18)
    ve = vb - 0.7
    ie = ve / r20
    vc = 12.0 - ie * r19
    vce = vc - ve
    say("   Vb = 12×%.1fk/(%.1fk+%.1fk) = %.3f V" % (r17 / 1e3, r17 / 1e3, r18 / 1e3, vb))
    say("   Ve = Vb − Vbe = %.3f − 0.70 = %.3f V -> Ie = %.3f mA" % (vb, ve, ie * 1e3))
    say("   Vc = 12 − Ie×150Ω = %.3f V；Vce = %.3f V；Pc = %.1f mW" % (vc, vce, vce * ie * 1e3))
    say("   注：P5-topology.md 写 Ic=40mA/Vce=6V；按 150Ω 计算 Vce=%.2fV，差 %.2fV（说明块为近似）"
        % (vce, 6 - vce))
    ile = -db(s_from_abcd(abcd_from_ladder(core, 144.7e6), 50.0)[1])
    say("   输入预滤插损 = %.2f dB（144.7MHz）；Si5351 +8dBm -> 基极 ≈ %+.1f dBm"
        % (ile, 8 - ile))
    say("   按设计 +17dBm 输出计，本级增益 ≈ %.1f dB（含预滤 %.2f dB）" % (17 - 8, ile))

    # ---- 末级 ----
    say()
    say("3.4 末级 2×2SC3357 并联 C 类")
    say("    集电极扼流 L19=1µH；负载 = 输出低通 50Ω（无独立匹配网络）")
    p12 = 0.92                     # PA 在 12V 满摆幅时可给的功率（设计值）
    vcc = 12.0
    say("    设计口径：12V 满摆幅时 PA 可给 PEP = %.2f W（= √(2·P·R) 电压摆幅 %.2f V）"
        % (p12, math.sqrt(2 * p12 * 50)))
    say("    m=0.75 -> Vmin=Vmax/7，Vmean=(Vmax+Vmin)/2，Vpk=(Vmax−Vmin)/2")
    say("    %-9s %9s %9s %9s %9s %9s" %
        ("Vmax/V", "Vmean", "Vpk", "Pc/W", "PEP/W", "V1_RF/V"))
    for vmax in [11.5, 12.0]:
        vmin = vmax / 7.0
        vmean = (vmax + vmin) / 2
        vpk = (vmax - vmin) / 2
        pc = p12 * (vmean / vcc) ** 2
        pep = p12 * (vmax / vcc) ** 2
        say("    %-9.2f %9.3f %9.3f %9.3f %9.3f %9.3f"
            % (vmax, vmean, vpk, pc, pep, math.sqrt(2 * pep * 50)))
    say("    -> Pc ≈ 0.28…0.30 W，PEP ≈ 0.85…0.92 W，与 RF-System.md 的 0.33W/0.92W 基本一致")
    say("       （0.33W 对应 12.0V 满摆幅、无滤波损耗的集电极值；实际按 0.30W 计）")
    say()
    say("    电流校核（I1 = 2P/V1，V1 = √(2PR)；2SC3357 Ic,max = 100 mA/管）")
    say("    %-8s %10s %10s %10s %10s %10s" %
        ("2θ/°", "I1pk/mA", "Ipk总/mA", "每管/mA", "η", "vs Imax"))
    for th_deg in [120, 150, 180]:
        th = math.radians(th_deg / 2)
        k1 = (th - math.sin(th) * math.cos(th)) / math.pi
        kdc = (math.sin(th) - th * math.cos(th)) / math.pi
        for tag, p, vrail in [("PEP", 0.92, 12.0), ("Pc", 0.30, 12.0 / 1.75)]:
            V1 = math.sqrt(2 * p * 50)
            I1 = 2 * p / V1
            Ipk = I1 / k1
            Idc = Ipk * kdc
            eta = p / (vrail * Idc)
            say("    %-8d %10.1f %10.1f %10.1f %9.1f%% %9.2f×  (%s, Vrail=%.2fV)"
                % (th_deg, I1 * 1e3, Ipk * 1e3, Ipk * 1e3 / 2, eta * 100,
                   (Ipk / 2) / 0.100, tag, vrail))
    say("    -> 即使按 180° 导通（B 类），PEP 峰值每管 1.92× Imax；C 类更差（2θ=120° 时 4.9×）。")
    say("       器件不会瞬间烧（Pc=1.2W，热余量足），但 hFE 在 0.2…0.5A 时明显下降，")
    say("       实际输出会低于 0.92W。结论：0.92W PEP 必须台架实测；不够就并第 3 只")
    say("       2SC3357 或换 RD01MUS1/RD06HVF1。")

    # ---- A2A ----
    say()
    say("3.5 A2A 调幅环路（BD139 串联调整 + TLV9061）")
    r9, r10, r11, c42 = 100e3, 33e3, 1e3, 100e-12
    G = 1 + r9 / r10
    say("    目标拓扑（修正后）：U7.OUT --R11-- Q6.B / Q7.G；R9 从 +PA144 反馈到 U7.IN−，")
    say("    R10 到地，C42 跨 R9；U7.IN+ = TONE_1K（MCP4725）。")
    say("    闭环增益 G = 1 + R9/R10 = 1 + 100k/33k = %.4f（%.2f dB）"
        % (G, 20 * math.log10(G)))
    fp = 1 / (2 * math.pi * r9 * c42)
    say("    C42 反馈极点 fp = 1/(2π·100k·100p) = %.1f kHz（对 1 kHz 音调衰减 %.3f dB）"
        % (fp / 1e3, -10 * math.log10(1 + (1000 / fp) ** 2)))
    say("    环路锁定：+PA144(t) = G·Vtone(t)  =>  m = Vpk_tone/Vdc_tone（与 G 无关）")
    say()
    say("    以 Vmax=12.0 V、m=0.75 反推（Voff = Vbe + Ib·R11 为固定偏置）：")
    for vmax in [12.0]:
        vmin = vmax / 7.0
        vmean = (vmax + vmin) / 2
        vpk = (vmax - vmin) / 2
        vdc = vmean / G
        vpkt = vpk / G
        say("    Vrail: %.3f…%.3f V（均值 %.3f，摆幅 %.3f）" % (vmin, vmax, vmean, vpk))
        say("    Vtone（DAC 输出）: DC %.3f V，峰 %.3f V，峰值合计 %.3f V（3.3V 轨的 %.0f%%）"
            % (vdc, vpkt, vdc + vpkt, 100 * (vdc + vpkt) / 3.3))
        say("    基极电压 Vb = Vrail + Vbe + Ib·R11：")
        for ib in [0.45e-3, 0.9e-3, 1.8e-3]:
            off = 0.7 + ib * r11
            say("      Ib=%.2f mA：Vb = %.2f…%.2f V（12V 母线余量 %+.2f V）"
                % (ib * 1e3, vmin + off, vmax + off, 12.0 - (vmax + off)))
    say("    -> R11=1k 时 Vb_max = 13.2…14.5 V，超过 12V 母线：运放无法输出，调制顶不到 100%。")
    say("       修正：① R11 降到 100Ω（Vb_max=12.8V，仍不够）；② 运放/基极驱动改 15V 轨")
    say("       （TLV9301，36V）或 BD139 换 PNP 串联调整（基极以 +12V 为参考）；")
    say("       ③ 或把 Vmax 限制到 10.8V（m=0.75 时 Pc 降到 0.24W，ERP 变差）。")
    say("       推荐 ②：+15V 小升压给调制器，Vb_max=12.9V 有余量，DAC 峰值 2.98V 也在 3.3V 内。")
    say()
    say("    PEP = Pc·(1+m)² = %.3f×(1.75)² = %.3f W" % (0.30, 0.30 * 1.75 ** 2))
    say("    调制度标定：软件调 DAC 的 Apk/Adc 比值，m = Apk/Adc；产线用解调器读 70–80% 即可。")
    say("    ★ 网表问题：_nets_round1.json 中 R11.2 落在 U7.IN−（MOD_FB），Q7_GATE/BD139 基极")
    say("      （Q6.1,Q7.1,R12.1）没有任何驱动源 —— 调制器驱动通路缺失，必须改正。")
    say("    ★ 器件问题：U7.5 接 +12V，而 TLV9061 绝对最大电源 5.5V，必换 TLV9301/TLV9361。")


# ============================================================================
if __name__ == '__main__':
    section_3v5()
    section_pa35()
    section_144()
    print()
    print("（本输出直接粘贴进 hardware/docs/RF-CALC.md）")
