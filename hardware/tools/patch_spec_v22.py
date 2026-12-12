import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\SCHEMATIC-DESIGN-SPEC.md"
t = io.open(p, encoding="utf-8").read()
repl = [
    ("UCC27517（U6）、IRF510（Q8）、TPS54331（U5）、7 阶 LPF",
     "UCC27517（U6）、IRF510（Q8）、TPS552872 Buck-Boost（U21）、7 阶 LPF"),
    ("└─ TPS54331 → +PA35V（3.5 MHz PA 漏极，FB 可调 6–12 V）",
     "└─ TPS552872 Buck-Boost → +PA35V（3.5 MHz PA 漏极，12.11 V，FB 注入可调约 6.7–12.1 V）"),
    ("| PA 电源 | `Vout = 0.8 × (1 + R14/R15)` = 0.8×(1+100k/6.8k) | **12.56 V** | TPS54331 DS |",
     "| PA 电源 | `Vout = 1.2 × (1 + R14/R15)` = 1.2×(1+100k/11k) | **12.11 V**（全电池范围稳压） | TPS552872 DS |"),
    ("→ IRF510 Class-C（漏极 TPS54331 调压）",
     "→ IRF510 Class-C（漏极 TPS552872 调压）"),
    ("`FB_35` 由 R14/R15 定 12.56 V；",
     "`FB_35` 由 R14/R15 定 12.11 V；"),
    ("`Vout=12.56−100k·I`：PWM 0%≈12.56 V（≈4 W），PWM 100%≈3.9 V，**6–12.5 V（1–4 W）对应 PWM 约 43–86%**；二极管保证 MCU 未驱动时不影响默认 12.56 V。",
     "`Vout=12.11−100k·I`：PWM 0%≈12.11 V（≈4.1 W），PWM 100%≈6.7 V（≈1.2 W）；二极管保证 MCU 未驱动时不影响默认 12.11 V。"),
    ("TPS54331DRG4→**TPS54331DR（C9865）**",
     "TPS54331DRG4→**TPS552872RYQR（C22427496，Buck-Boost）**"),
    ("| **V2.1** | **2026-12-12** | **J5/J7 合并（单 BNC 直连）+ TPS54331 FB PWM 注入（GPIO21，1–5 W）；100 网络 / 165 位号 / 电子料 ¥97.50** |",
     "| **V2.2** | **2026-12-12** | **J5/J7 合并 + TPS552872 Buck-Boost 12.1 V + Q14 NPN 键控；107 网络 / 176 位号 / 电子料待重算** |"),
]
for a, b in repl:
    if a not in t:
        print("MISS:", a[:40])
    t = t.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="").write(t)
print("done")
