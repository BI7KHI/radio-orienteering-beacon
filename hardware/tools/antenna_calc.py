#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
antenna_calc.py -- ARDF 信标 天线与馈线计算书（可复算）

覆盖：
  4. 3.5 MHz 8 m 拉杆 + 底部加感：鞭体电容、辐射电阻、加感量、线圈设计
     (Wheeler 公式/Q/抽头)、base/centre/top 加感对比、1:4 un-un
  5. 144 MHz 半波偶极 / 正交偶极(turnstile) 尺寸
  6. VSWR / 馈线损耗 / ERP

元件/结构参数全部来自：
  hardware/bom/ARDF-Beacon-HW_BOM.csv、hardware/docs/RF-System.md、
  assets/documents/Hardware-Solution.md（8 m 拉杆 + 3 根 8 m 地网）
运行： python hardware/tools/antenna_calc.py
依赖：仅 Python 3 标准库。
"""

import math

C0 = 299_792_458.0           # m/s
EPS0 = 8.854_187_817e-12     # F/m
MU0 = 4e-7 * math.pi         # H/m
RHO_CU = 1.724e-8            # Ω·m

OUT = []
def say(s=""):
    OUT.append(s)
    print(s)

def hdr(t):
    say()
    say("=" * 78)
    say(t)
    say("=" * 78)

# ----------------------------------------------------------------------------
# 天线基础公式
# ----------------------------------------------------------------------------
def lam(f):
    return C0 / f

def whip_cap(h, a):
    """细直圆柱单极子对地电容：C = 2πε0·h / (ln(2h/a) − 1)，a = 半径。"""
    return 2 * math.pi * EPS0 * h / (math.log(2 * h / a) - 1)

def rr_mono(h, f):
    """短单极子辐射电阻：Rr = 40π²(h/λ)²（三角电流）；等效式 160π²(he/λ)², he=h/2。"""
    return 40 * math.pi ** 2 * (h / lam(f)) ** 2

def rr_from_he(he, f):
    return 160 * math.pi ** 2 * (he / lam(f)) ** 2

def skin_depth(f, rho=RHO_CU):
    return math.sqrt(rho / (math.pi * f * MU0))

def wheeler_uH(a_in, b_in, N):
    """Wheeler 单层螺线管：L(µH) = a²N²/(9a+10b)，a/b 为半径/长度，单位英寸。"""
    return a_in ** 2 * N ** 2 / (9 * a_in + 10 * b_in)

def coil_turns_for_L(L_uH, D_mm, d_mm):
    """给定骨架直径、线径（密绕），求达到 L_uH 的匝数（迭代 Wheeler）。"""
    a_in = (D_mm / 2) / 25.4
    N = 20
    for _ in range(200):
        b_in = N * d_mm / 25.4
        Lc = wheeler_uH(a_in, b_in, N)
        N = N * math.sqrt(L_uH / Lc)
    return N

def coil_Q(N, D_mm, d_mm, f, prox=2.0):
    """单层空心线圈 Q 估算：Rac = Rdc·(r/(2δ))·prox。"""
    r = d_mm / 2000.0
    l = N * math.pi * D_mm / 1e3
    A = math.pi * r ** 2
    Rdc = RHO_CU * l / A
    delta = skin_depth(f)
    Rac = Rdc * (r / (2 * delta)) * prox if r > delta else Rdc
    L = wheeler_uH((D_mm / 2) / 25.4, N * d_mm / 25.4, N) * 1e-6
    return 2 * math.pi * f * L / Rac, L, Rdc, Rac

# ============================================================================
# 4. 3.5 MHz 加载天线
# ============================================================================
def section_whip():
    hdr("4. 3.5 MHz 8 m 拉杆（底部加感）")
    f = 3.55e6
    f_lo, f_hi = 3.51e6, 3.60e6
    h = 8.0
    a = 2.0e-3                       # 等效半径：根部 Ø4 mm / 梢部 Ø2 mm，取 2 mm
    say("4.1 基本量：λ(3.51/3.55/3.60 MHz) = %.3f / %.3f / %.3f m"
        % (lam(f_lo), lam(f), lam(f_hi)))
    say("    h=8.00 m -> h/λ = %.4f (3.55 MHz)（短天线，三角电流近似成立）"
        % (h / lam(f)))
    say()
    say("4.2 鞭体电容 C = 2πε0·h/(ln(2h/a)−1)，a=%.1f mm（半径）" % (a * 1e3))
    say("    %-8s %14s %14s %14s %14s" % ("h/m", "C/pF(a=1mm)", "C/pF(a=2mm)", "C/pF(a=3mm)", "C/pF(a=4mm)"))
    for hh in [5, 6, 7, 8, 9, 10]:
        row = ["%-8.1f" % hh]
        for aa in [1e-3, 2e-3, 3e-3, 4e-3]:
            row.append("%12.2f" % (whip_cap(hh, aa) * 1e12))
        say("    " + " ".join(row))
    C8 = whip_cap(8.0, a)
    say("    取 h=8.00 m、a=2 mm：C = %.2f pF（对应 Xc = %.1f Ω @3.55 MHz）"
        % (C8 * 1e12, 1 / (2 * math.pi * f * C8)))

    say()
    say("4.3 辐射电阻")
    say("    短单极子（三角电流）：Rr = 40π²(h/λ)² = %.3f Ω @h=8m" % rr_mono(8.0, f))
    say("    等价写法：Rr = 160π²(he/λ)²，he = h/2 = 4.000 m -> %.3f Ω（同一结果）"
        % rr_from_he(4.0, f))
    say("    说明：40π²(h/λ)² 是单极子公式（镜像法：= 全长 2h 偶极子的一半）；")
    say("          偶极子 Rr = 20π²(l/λ)²，l=2h -> 80π²(h/λ)²，一半即 40π²(h/λ)²。")
    say("          160π²(h/λ)² 只能用在 he=h（均匀电流/top loading）的场合，")
    say("          把物理高度 h 代入会高估 4 倍，切勿混用。")
    say()
    say("    %-8s %10s %12s %14s %12s" % ("h/m", "C/pF", "Xc/Ω", "L@3.55MHz/µH", "Rr/Ω"))
    for hh in [5, 6, 7, 8, 9, 10]:
        cc = whip_cap(hh, a)
        say("    %-8.1f %10.2f %12.1f %14.2f %12.3f"
            % (hh, cc * 1e12, 1 / (2 * math.pi * f * cc),
               1 / ((2 * math.pi * f) ** 2 * cc) * 1e6, rr_mono(hh, f)))

    say()
    say("4.4 加感量 L = 1/(ω²C)，h=8m、C=%.2f pF" % (C8 * 1e12))
    say("    %-10s %14s" % ("f/MHz", "L/µH"))
    for ff in [3.51e6, 3.52e6, 3.55e6, 3.60e6]:
        cc = whip_cap(8.0, a)
        say("    %-10.3f %14.3f" % (ff / 1e6, 1 / ((2 * math.pi * ff) ** 2 * cc) * 1e6))
    L8 = 1 / ((2 * math.pi * f) ** 2 * C8)
    say("    设计值（3.55 MHz）：L = %.2f µH" % (L8 * 1e6))

    # --- 线圈设计 ---
    say()
    say("4.5 加感线圈设计（空心镀银，单层密绕，带抽头）")
    say("    按最大需求设计：7.2 m 展开需 L=%.2f µH（C=%.2f pF）"
        % (1 / ((2 * math.pi * f) ** 2 * whip_cap(7.2, a)) * 1e6, whip_cap(7.2, a) * 1e12))
    D_mm, d_mm = 40.0, 1.628        # Ø40 mm 骨架，AWG14
    Lmax = 1 / ((2 * math.pi * f) ** 2 * whip_cap(7.2, a))
    say("    骨架 Ø%.1f mm，AWG14（Ø%.3f mm）密绕，目标满匝 L = %.2f µH"
        % (D_mm, d_mm, Lmax * 1e6))
    N = coil_turns_for_L(Lmax * 1e6, D_mm, d_mm)
    Ni = int(math.ceil(N))
    b = Ni * d_mm
    Li = wheeler_uH(D_mm / 2 / 25.4, b / 25.4, Ni)
    Qc, Lc, Rdc, Rac = coil_Q(Ni, D_mm, d_mm, f)
    say("    Wheeler：L(µH) = a²N²/(9a+10b)，a=%.3f in，b=%.3f in，N=%d"
        % (D_mm / 2 / 25.4, b / 25.4, Ni))
    say("    -> L = %.2f µH，绕组长度 = %.1f mm，用线 %.2f m"
        % (Li, b, Ni * math.pi * D_mm / 1e3))
    say("    Rdc = %.3f Ω；δ(3.55MHz) = %.1f µm；Rac/Rdc ≈ %.1f（含邻近效应系数 2）"
        % (Rdc, skin_depth(f) * 1e6, Rac / Rdc))
    say("    -> Rac = %.2f Ω，空载 Q = ωL/Rac ≈ %.0f（理想上限）" % (Rac, Qc))
    say("    工程取值：Q = 200（骨架介质损耗、地网/金属靠近、湿度都会拉低；")
    say("    Q=100/200/300 的效率灵敏度见 4.6）")
    say()
    say("    抽头设计（覆盖 7.2…8.6 m 展开；L ∝ N²，按 Wheeler 逐点反算）：")
    say("    %-8s %10s %10s %12s %12s" % ("h/m", "C/pF", "L/µH", "匝数", "抽头位置/mm"))
    for hh in [7.2, 7.5, 7.8, 8.0, 8.2, 8.4, 8.6]:
        cc = whip_cap(hh, a)
        LL = 1 / ((2 * math.pi * f) ** 2 * cc) * 1e6
        NN = coil_turns_for_L(LL, D_mm, d_mm)
        say("    %-8.1f %10.2f %10.2f %12.1f %12.1f"
            % (hh, cc * 1e12, LL, NN, NN * d_mm))
    say("    -> 8.00 m 名义工作点用第 46 匝（距底 75.2 mm）；线圈预留 50 匝。")

    # --- 损耗与效率 ---
    Rgnd = 3.0               # 3 根 8 m 地网
    Rcond = 0.31             # 鞭体铜损
    Rr8 = rr_mono(8.0, f)
    say()
    say("4.6 损耗与效率（Q=200 -> Rcoil = ωL/Q = %.2f Ω）" % (2 * math.pi * f * L8 / 200))
    for q in [100, 200, 300]:
        Rcoil = 2 * math.pi * f * L8 / q
        Rt = Rr8 + Rcoil + Rgnd + Rcond
        eta = Rr8 / Rt
        say("    Q=%3d：Rcoil=%5.2f Ω，R_total=%5.2f Ω，η=%5.1f%%，8m 时 ERP(5W)=%.2f W"
            % (q, Rcoil, Rt, eta * 100, 5 * eta))
    Rcoil = 2 * math.pi * f * L8 / 200
    Rt = Rr8 + Rcoil + Rgnd + Rcond
    eta = Rr8 / Rt
    say("    设计点：η = %.1f%%（Rr=%.2f，Rcoil=%.2f，Rgnd=%.2f，Rcond=%.2f Ω，合计 %.2f Ω）"
        % (eta * 100, Rr8, Rcoil, Rgnd, Rcond, Rt))
    say()
    say("4.6b 展开长度 5/6/7/8/9 m 汇总（Q=200、Rgnd=3 Ω、Rcond=0.31 Ω、3.55 MHz）")
    say("    %-6s %9s %10s %10s %9s %9s %10s %10s" %
        ("h/m", "C/pF", "L/µH", "Xc/Ω", "Rr/Ω", "Rcoil/Ω", "η", "ERP(5W)"))
    for hh in [5, 6, 7, 8, 9]:
        cc = whip_cap(hh, a)
        LL = 1 / ((2 * math.pi * f) ** 2 * cc)
        rc = 2 * math.pi * f * LL / 200
        rr = rr_mono(hh, f)
        rt = rr + rc + Rgnd + Rcond
        e = rr / rt
        say("    %-6.1f %9.2f %10.2f %10.1f %9.3f %9.2f %9.1f%% %9.2f W"
            % (hh, cc * 1e12, LL * 1e6, 1 / (2 * math.pi * f * cc), rr, rc, e * 100, 5 * e))

    # --- base / centre / top 对比 ---
    say()
    say("4.7 base / centre / top 加感对比（同一 h=8m、同一 Q=200）")
    say("    一阶模型：he/h = 0.5 + 0.35·(z_c/h)；线圈电流比 I_c/I0 = cos(π·z_c/(2h))；")
    say("    Rcoil_eff = (I_c/I0)²·ωL/Q；Rr = 160π²(he/λ)²。此为工程近似，±20%。")
    say("    %-10s %8s %8s %8s %9s %9s %9s" %
        ("加载方式", "z_c/h", "he/m", "Rr/Ω", "Rcoil_eff", "η", "ERP/5W"))
    for name, zc in [("base(底部)", 0.0), ("centre(中部)", 0.5), ("top(顶帽)", 1.0)]:
        he = (0.5 + 0.35 * zc) * 8.0
        rr = rr_from_he(he, f)
        Ic = math.cos(math.pi * zc / 2.0)
        rc = (Ic ** 2) * 2 * math.pi * f * L8 / 200
        rt = rr + rc + Rgnd + Rcond
        e = rr / rt
        say("    %-10s %8.2f %8.2f %8.3f %9.2f %8.1f%% %8.2f W"
            % (name, zc, he, rr, rc, e * 100, 5 * e))
    say("    结论：底部加感效率最低，但 8 m 拉杆是连续伸缩结构，中部/顶部加感需要")
    say("          在杆身中间断开加装线圈支架，抗风与防水都是新失效点。")
    say("          「top(顶帽)」一行按电容帽（top hat）建模，铜帽自身损耗可忽略；")
    say("          若在顶部串加感线圈，则线圈仍流过 0.1…0.3 I0 的电流，效率介于中/顶之间。")
    say("          本项目推荐【底部加感 + 抽头】，用『长杆 + 低损耗地网』补效率。")

    # --- un-un ---
    say()
    say("4.8 1:4 un-un 与馈电点")
    say("    谐振时馈电点 R = Rr+Rcoil+Rgnd+Rcond = %.2f Ω（电抗≈0）" % Rt)
    for ratio, turns in [(1, "1:1"), (4, "2:1"), (9, "3:1")]:
        zt = Rt * ratio
        vswr = max(zt / 50.0, 50.0 / zt)
        say("    %s（阻抗 %d:1）：%.1f Ω × %d = %.1f Ω -> VSWR vs 50Ω = %.2f"
            % (turns, ratio, Rt, ratio, zt, vswr))
    say("    -> 选 1:4（匝比 2:1），馈电点变换为 %.1f Ω，VSWR = %.2f"
        % (Rt * 4, max(Rt * 4 / 50, 50 / (Rt * 4))))
    say("    实现：双孔磁环 BN-43-202 上双线并绕 12T+12T（或 FT50-43 双线 2×14T），")
    say("    Lm ≈ %.0f µH（12T，AL≈1000 nH/N²）>> 50/ω = %.1f µH，3.5 MHz 可用。"
        % (1000e-9 * 144 * 1e6, 50 / (2 * math.pi * 3.51e6) * 1e6))

    # --- 推荐杆长 ---
    say()
    say("4.9 推荐展开长度")
    say("    h=8.00 m：C=%.1f pF，L=%.1f µH，Rr=%.2f Ω，η=%.1f%%" % (C8 * 1e12, L8 * 1e6, Rr8, eta * 100))
    say("    h=7.50 m：C=%.1f pF，L=%.1f µH，Rr=%.2f Ω，η=%.1f%%"
        % (whip_cap(7.5, a) * 1e12, 1 / ((2 * math.pi * f) ** 2 * whip_cap(7.5, a)) * 1e6,
           rr_mono(7.5, f),
           rr_mono(7.5, f) / (rr_mono(7.5, f) + 2 * math.pi * f * (1 / ((2 * math.pi * f) ** 2 * whip_cap(7.5, a))) / 200 + Rgnd + Rcond) * 100))
    say("    推荐：全展 8.00 m（机械上限，η 最高）；若风大/场地受限退到 7.50 m，")
    say("          η 32.6%% -> 29.2%%（-0.5 dB），ERP(5W) 1.63 -> 1.31 W，仍可用。")
    say("          抽头覆盖 7.2–8.6 m，现场按 VSWR 最小选抽头。")

# ============================================================================
# 5. 144 MHz 天线
# ============================================================================
def section_144ant():
    hdr("5. 144 MHz 天线尺寸")
    say("5.1 半波偶极：总长 = (λ/2)·k，k 为端效应缩短系数")
    say("    k = 1 − 0.225/ln(2l/d)（l/d=100…10000 范围内与文献谐振长度表吻合 ±1%）")
    say("    取 d = 6 mm 铝管/铜管（l≈1.0 m，l/d≈170）：")
    for ff in [144.5e6, 144.7e6, 144.9e6]:
        l0 = lam(ff) / 2
        d = 6e-3
        k = 1 - 0.225 / math.log(2 * l0 / d)
        Ltot = l0 * k
        say("    f=%.1f MHz：λ/2=%.1f mm，k=%.4f，总长=%.1f mm，每臂=%.1f mm"
            % (ff / 1e6, l0 * 1e3, k, Ltot * 1e3, Ltot * 1e3 / 2))
    say()
    say("    直径修正（f=144.7 MHz）：")
    say("    %-10s %10s %12s %12s" % ("d/mm", "l/d", "k", "总长/mm"))
    for d in [2e-3, 4e-3, 6e-3, 8e-3, 10e-3]:
        l0 = lam(144.7e6) / 2
        k = 1 - 0.225 / math.log(2 * l0 / d)
        say("    %-10.1f %10.0f %12.4f %12.1f" % (d * 1e3, l0 / d, k, l0 * k * 1e3))
    say("    推荐：d=6 mm，总长 996 mm（每臂 498 mm），端部各留 10 mm 折返微调余量。")
    say("    频带 144.5–144.9 MHz（0.28%）远小于偶极子驻波带宽（~10%），")
    say("    一组尺寸即可覆盖三个频点。")
    say()
    say("5.2 正交偶极（turnstile，水平圆极化，水平面全向）")
    say("    两副半波偶极在水平面正交（一南一北 / 一东一西），90° 相位差馈电：")
    say("    - 偶极 1：东-西，总长 996 mm（每臂 498 mm）")
    say("    - 偶极 2：南-北，同上，与偶极 1 同中心正交")
    say("    - 90° 移相：λ/4×VF 同轴线。λ/4(144.7)=518.2 mm，RG-58 VF=0.66 -> 342 mm")
    say("      （或集总 LC 移相，体积更小）")
    say("    - 1:1 巴伦（扼流套 5 匝同轴绕 Ø30 mm）")
    say("    - 架高 2.5 m（规则 T2.8: 2–3 m）")
    say("    - 增益 ≈ 0 dBd（峰值），轴向比 <2 dB，水平面不圆度 <3 dB")
    say("    注：两副共面水平偶极 90° 正交+90° 相位 -> 辐射场仍全在水平面内")
    say("        （E 矢量在水平面旋转）=> 满足 T2.8『horizontal』且水平面全向。")

# ============================================================================
# 6. VSWR / 馈线 / ERP
# ============================================================================
def section_feed():
    hdr("6. VSWR / 馈线 / ERP")
    f35 = 3.55e6
    a = 2e-3
    h = 8.0
    C8 = whip_cap(h, a)
    L8 = 1 / ((2 * math.pi * f35) ** 2 * C8)
    Rr = rr_mono(h, f35)
    Rcoil = 2 * math.pi * f35 * L8 / 200
    Rgnd, Rcond = 3.0, 0.31
    Rt = Rr + Rcoil + Rgnd + Rcond
    Zf = 4 * Rt
    vswr_ant = max(Zf / 50, 50 / Zf)
    say("6.1 3.5 MHz 馈电点 VSWR（经 1:4 un-un）")
    say("    R_total=%.2f Ω -> un-un 后 %.1f Ω -> VSWR(50Ω)=%.2f；失配损耗=%.2f dB"
        % (Rt, Zf, vswr_ant, -10 * math.log10(1 - ((Zf - 50) / (Zf + 50)) ** 2)))
    say()
    say("6.2 5 m 馈线损耗（厂家典型数据 @25°C，制造公差 ±15%，FAT 必须实测）")
    say("    %-12s %14s %14s" % ("电缆", "@3.55MHz", "@144.7MHz"))
    for nm, l35, l144 in [("RG-58A/U", 0.0215, 0.197), ("RG-316", 0.0490, 0.326)]:
        say("    %-12s %11.3f dB/m %9.3f dB/m -> 5m: %.2f dB / %.2f dB"
            % (nm, l35, l144, l35 * 5, l144 * 5))
    say("    来源：Belden 8219 (RG-58A/U) 1MHz 0.4 / 10MHz 1.3 / 50MHz 3.1 /")
    say("          100MHz 4.5 / 200MHz 6.6 dB/100ft；L-com RG316/U 50MHz 5.6 /")
    say("          100MHz 8.3 / 200MHz 12.0 dB/100ft；3.55MHz 处按 √f 内插/外推。")
    say("    含 VSWR 附加损耗：0.05 dB @VSWR1.15（可忽略）")
    say()
    say("6.3 3.5 MHz ERP（conducted -> ERP）")
    say("    η_ant = %.3f（见 4.6）；馈线 RG-58 5 m = 0.11 dB" % (Rr / Rt))
    say("    %-10s %14s %14s %14s" % ("P_cond/W", "P_ant/W", "ERP/W", "dBm ERP"))
    for p in [1.0, 3.0, 5.0]:
        pant = p * 10 ** (-0.11 / 10)
        erp = pant * Rr / Rt
        say("    %-10.1f %14.3f %14.3f %14.2f" % (p, pant, erp, 10 * math.log10(erp * 1e3)))
    say("    注：T2.6 只考核『输出功率 1…5 W』（传导），ERP 仅用于可听性论证。")
    say()
    say("6.4 144 MHz ERP（PA 输出 -> 天线口 -> ERP）")
    say("    输出低通插损 0.69 dB（见 lpf_calc.py 3.2），馈线 RG-58 5 m = 0.98 dB，")
    say("    正交偶极增益 0 dBd。")
    say("    %-10s %12s %12s %12s %12s" % ("口径", "P_PA/W", "天线口/W", "馈线后/W", "ERP/W"))
    for tag, p in [("载波", 0.30), ("PEP(m=0.75)", 0.92)]:
        p_filt = p * 10 ** (-0.69 / 10)
        p_feed = p_filt * 10 ** (-0.98 / 10)
        say("    %-10s %12.3f %12.3f %12.3f %12.3f" % (tag, p, p_filt, p_feed, p_feed))
    say("    -> ERP_carrier=0.204 W（<0.25 下限！）ERP_PEP=0.626 W（在 0.25–1 W 内）")
    say("    修正方案：Pc 提到 0.31 W、输出低通 IL≤0.50 dB、馈线改 2 m RG-58（0.39 dB）：")
    p_filt = 0.31 * 10 ** (-0.50 / 10)
    p_feed = p_filt * 10 ** (-0.39 / 10)
    say("       ERP_carrier = %.3f W（>=0.25）；PEP = %.2f W -> ERP_PEP = %.3f W（<=1）"
        % (p_feed, 0.31 * 1.75 ** 2, 0.31 * 1.75 ** 2 * 10 ** (-0.50 / 10) * 10 ** (-0.39 / 10)))

if __name__ == '__main__':
    section_whip()
    section_144ant()
    section_feed()
    print()
    print("（本输出直接粘贴进 hardware/docs/RF-CALC.md）")
