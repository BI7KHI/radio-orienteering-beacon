# 3.5 MHz VSWR 定向耦合器设计（Tandem Match / Stockton 桥）

> 目的：替换当前 P6 上“FWD/REV 同取自 ANT_3V5”的无效检波，提供真正的正向/反向功率采样。
> 参考：C. G. Sontheimer 专利 US 3,426,298；Giangrandi “The Tandem match – a closer look”；G4FON Stockton Bridge（FT37-43，12T）。
> 版本：V1　日期：2026-12-12　适用：P5_PA_3V5（PA 输出）→ P6_Antenna（天线口）

## 1. 拓扑

```
PA LPF 输出 ANT_LPF ──(TR1 初级 1T，穿过磁环)── ANT_PORT ── J7 BNC ── 天线
                                                │
                                     TR2 初级 12T（线对地）
                                                │
                                               GND

TR1 次级 12T： 一端 GND，另一端 FWD_SAMPLE
TR2 次级 1T ： FWD_SAMPLE ── REF_SAMPLE

FWD_SAMPLE ── R89 50Ω ── GND ── D4(BAT54S) → RC → U8 → ADC_VSWR_FWD
REF_SAMPLE ── R90 50Ω ── GND ── D5(BAT54S) → RC → U9 → ADC_VSWR_REV
```

- TR1：电流变压器（初级=主线 1 匝，次级 12 匝）。
- TR2：电压变压器（初级=12 匝跨线对地，次级=1 匝，串在 FWD/REF 采样节点之间）。
- 两个变压器相同（1:12），因此电流/电压采样比相等，50 Ω 端口阻抗保持。
- R89/R90 为采样端 50 Ω 终端；两只 50 Ω 负载在 TR2 次级上串联，对 TR1 次级电流呈并联。

## 2. 计算

| 项 | 公式 | 结果 |
|---|---|---|
| 匝比/耦合 | N=12，耦合系数 1/N | **−21.58 dB** |
| 3.3 W 时采样功率 | 3.3/12² | **22.9 mW** |
| 采样电压（50 Ω） | Vrms=√(P·50)，Vpk=√2·Vrms | 1.07 Vrms / **1.51 Vpk** |
| 1 W 时采样 | 1/144 | 6.9 mW / 0.83 Vpk |
| VSWR=3（ρ=0.5）反射采样 | Pref=0.25·Pfw | 5.7 mW / 0.76 Vpk（3.3 W 时） |
| 检波输出（BAT54S，Vf≈0.25 V） | Vpk−Vf | 3.3 W：**≈1.26 V**；1 W：≈0.58 V |
| TLV9061 输入 | 绝对最大 3.8 V | **安全（无需再分压）** |
| 终端电阻功耗 | 最大 4 W/144≈28 mW | R89/R90 选 0.25 W 足够 |
| 方向性目标 | 磁环对称 + 1% 50 Ω | ≥20 dB（Layout 后 VNA 实测） |
| 插入损耗 | 1T 主线 + 磁芯 | 目标 <0.2 dB（3.5 MHz） |

## 3. 磁芯与绕法

- 磁芯：**FT37-43**（φ9.5 mm，43 材料）或 **BN-43-202 双孔磁芯**；3.5 MHz 下 12T 电感约 50–60 µH，Z≈1.1–1.3 kΩ ≫ 50 Ω。
- TR1：主线用 1 匝（绝缘导线或细同轴）穿过磁环；12T 次级绕在同一磁环上，一端接地，一端到 FWD_SAMPLE。
- TR2：12T 初级绕在磁环上，跨接 ANT_PORT 与 GND；1T 次级穿过同一磁环，接 FWD_SAMPLE/REF_SAMPLE。
- 两只变压器分别用独立磁环（或同一双孔磁芯的两孔），绕组方向按图；若 FWD/REV 反了，交换 TR2 次级两端即可。
- 走线：FWD/REF 采样节点到检波器 <20 mm；50 Ω 终端紧靠采样节点；避免与 PA 漏极/栅极走线平行。

## 4. 原理图改动（待实施）

1. 删除 R64/R66（原 10 k 分压）与 R87/R88（1 k 分压）——耦合器已提供 −21.6 dB，检波器直接接 50 Ω 采样节点。
2. `ANT_3V5` 拆为 `ANT_LPF`（L4 输出）与 `ANT_PORT`（J7/D7），中间为 TR1 初级 1T（原理图用“穿心线”+注记表示）。
3. 新增：
   - TR1 次级：12T 电感（FWD_SAMPLE–GND）；
   - TR2 初级：12T 电感（ANT_PORT–GND）；
   - TR2 次级：1T 电感（FWD_SAMPLE–REF_SAMPLE）；
   - R89/R90：50 Ω 1% 0805/1206（FWD/REF 对地）。
4. D4/D5 检波与 U8/U9 缓冲保持不变；C37/C50 100 nF、R61/R62 10 k 保持。
5. D7（SMBJ30A）保留在 ANT_PORT；Layout 后实测其 Cj 对 3.5 MHz VSWR 的影响。

## 5. 验收

- 50 Ω 负载：FWD 电压对应 3.3 W 时约 1.5 Vpk，REV <0.1 V；
- 开路/短路：REV 明显上升，FWD/REV 分离度 ≥20 dB（VNA 或已知负载比对）；
- 插入损耗 <0.2 dB（3.5 MHz，50 Ω）；
- 与 PA 输出 LPF 的相互作用：在 3.51–3.60 MHz 内 VSWR ≤1.2。

## 6. 说明

- 该耦合器为**手工绕制磁性件**，不在 LCSC BOM 内；PCB 需预留两只磁环的焊盘/过线孔与 50 Ω 终端位置。
- 当前原理图仍为“FWD/REV 同节点”旧接法（F-09）；本文件为 Layout 前必须完成的设计输入，实施后重跑网表/DRC。
