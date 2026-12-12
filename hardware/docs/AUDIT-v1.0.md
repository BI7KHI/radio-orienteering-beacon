# ARDF 信标原理图审计与修复记录 v1.0

> 日期：2026-12-13　对象：`hardware/eda/ARDF-Beacon-HW/ARDF-Beacon-HW.eprj3`
> 方法：嘉立创 EDA CLI 无头会话读网表 + 逐页 DRC + 引脚级手册核对 + 立创商城价格/库存
> 结论：两轮审计共修改 **8 项**（1 项致命、2 项启动/上电安全、5 项拓扑/成本），
> 最终 **171 位号 / 101 网络 / 494 已连引脚 / 44 NC / 0 单脚网 / 6 页 DRC 0**。

---

## 1. 审计方法

| 环节 | 工具/数据 | 说明 |
|---|---|---|
| 读工程 | `lceda-pro invoke`（无头） | `dmt_Project.getCurrentProjectInfo` → 6 页 |
| 网表 | `sch_Netlist.getNetlist('JLCEDA')` | 逐脚 `pinInfoMap[].net` |
| 连通性 | `sch_Drc.check(true,false,true)` | 每页关闭/重开后取详细结果 |
| 器件几何 | `sch_SourcePin.getGeometry` | 引脚坐标、旋转，用于改线前后比对 |
| 手册 | `assets/datasheet/*.pdf` → PyMuPDF | 引脚表、绝对最大值、典型应用、公式 |
| 外部资料 | LCSC API、AO3407/CH224/SMBJ30A 手册 | 补本机缺的手册与价格 |

> 每次写入后 `waitForAllDocsConsistent` + `waitForPersistReady`，再关闭/重开全部图页读网表；
> 器件值的修改优先用 `replace`，符号外框不一致时改用「remove + 同位置 add + 改位号」。

---

## 2. 第一轮：两处确认错误

### 2.1 【致命】D10 蜂鸣器续流二极管反接

| 项 | 修复前 | 修复后 |
|---|---|---|
| 引脚 K（pin1） | (350,340) → `BZ_N` | (390,340) → **`+3V3`** |
| 引脚 A（pin2） | (390,340) → `+3V3` | (350,340) → **`BZ_N`** |

- BZ1 接在 `+3V3` 与 `BZ_N` 之间，Q13 低边开关；续流二极管必须反偏（K 接 `+3V3`）。
- 修复前正偏并在蜂鸣器两端：Q13 关断时蜂鸣器只剩 0.7 V；Q13 导通时 +3V3→D10→Q13→GND 无限流短路。
- 同页 D9、D3、D1、D7 方向都正确，只有 D10 反了。
- 修复：旋转 180°（K 在 −20、A 在 +20，两脚精确落回原导线端点，无需改线）。
- 复验：`D10.K=+3V3`、`D10.A=BZ_N`，DRC 0。

### 2.2 R31 100 kΩ → 10 kΩ（GPIO8/ENC_A 启动裕量）

- GPIO8 是 strapping 脚，SPI 启动需为 1；原 R31 100 k + C51 100 nF 的 τ=10 ms 与 EN 的 RC 相同，
  复位释放点（13.9 ms）GPIO8 = 2.47 V，恰在 2.475 V 门限；容差最坏 → 2.24 V → 下载模式。
- 改 10 k 后 τ=1 ms，同时刻 3.30 V。
- 第二轮进一步把 ENC_A 整体移出 GPIO8（见 §3.2）。

---

## 3. 第二轮：按产品需求执行的 6 项修改

> 决策原则：先保电气/射频正确性与上电安全，再保可采购性与成本；能用 1–2 个器件解决的
> 不改拓扑，必须改拓扑的只动最小网络。

### 3.1 D7 天线口 TVS —— 删除

- SMBJ30A 结电容数百 pF（TWGMC 同规格标称 390 pF），3.5 MHz 下约 116 Ω，与 50 Ω 并联后约 34.9 Ω；
  约 **30% 功率**（4 W 时 ≈1.2 W）耗在 TVS 上，且 Cj 随电压变化产生失真。
- 处理：`removePinWires` + `component.remove`。
- 复验：`ANT_3V5` = L4.2 + J7.5（2 脚），GND 保留 J7 四脚。

### 3.2 ENC_A 从 GPIO8 移到 GPIO1 —— 消除 strapping 风险

- 原 `ENC_A`：ENC1.1、C51.2、R31.1、U3.22（GPIO8）。
- 处理：在 U3.13（GPIO1）加 `ENC_A` 命名短桩（同名并入），再 `removePinWires` 切断 U3.22，
  最后对 U3.22 置 **No-Connect**。
- 复验：`ENC_A` = ENC1.1、C51.2、R31.1、**U3.13**；U3.22 = NC；DRC 0。
- 固件影响：ENC_A 改为 GPIO1。

### 3.3 PA 上电键控 —— 硬件默认关断

- 原：GPIO20 复位弱上拉（≈45 k）+ R25 10 k / R82 4.7 k → 基极 1.05 V → Q14 导通 → PA 加电。
- 处理：**新增 R91 4.7 k 到 GND**（GPIO 节点），**R25 10 k → 1 k**。
  - 复位：3.3×4.7/(45+4.7) ≈ **0.31 V** → Q14 截止；
  - 驱动高：基极钳位 0.75 V，基极电流 ≈2.4 mA → Q14 饱和。
- 复验：`KEY_PA_MCU` = R25.1、U3.30、R91.2；R91 放在 (470,520)，页内无越界/重叠告警。

### 3.4 电源路径 —— 负载从 BAT 移到 SYS

- 原：Q11 源极 = `BAT_B+`，负载与电池同节点；充电终止判据含负载电流，ship mode 不能切系统。
- 处理：切断 Q11.S 旧线，加 `SYS_C` 短桩；R47（栅极上拉）与 C47（栅源电容）同步改接到 `SYS_C`。
- 复验：`SYS_C` = Q11.2、R47.1、C47.1、U11.25、C68.1、C69.1、C70.1；
  `BAT_B+` = J9.1、U11.22/23、C43/C45/C49/C66/C67、R58/R70/R67/R42/R21（不含 Q11）。
- 副作用处理：删旧线时 R47/C47 一并掉线（CHECKFLOATPIN ×2），已用两条 `SYS_C` 线补回。

### 3.5 BQ77915 均衡电流 —— RIN 33 Ω → 100 Ω

- 手册 §9.2 示例：4.1 V、25 mA 对应约 164 Ω（含内部 RBAL ≈14 Ω，两个 RIN 各 75 Ω）。
- 原 33 Ω → 4.2/(66+14) ≈ **52 mA**，处手册 50 mA 绝对最大值。
- 处理：R40/R41/R42 换 100 Ω（C22775）→ 4.2/(200+14) ≈ **20 mA**。
- 复验：R40/R41/R42 值 100 Ω，网络 VC1/VC2/VC3 不变。

### 3.6 散热器 —— 删除 HS1 符号，改机械件

- HS1（FA-T220-25E，C7466756）单价 ¥20.10、库存 0，占电子料 14%。
- 处理：删除符号（两脚原本都接 GND），改为 TO-220 背部通用的 25×25×15 铝散热片 + 绝缘垫 + 导热硅脂，
  列入机械 BOM（约 ¥2–3）。
- 热核算：Pd≈3.27 W，Rth_sa≈8 °C/W → Tj ≈ 40 + 3.27×(3.5+1+8) ≈ **81 °C**，余量足够。
- 复验：器件 171、GND 143 脚、DRC 0。

---

## 4. 未修改项与理由

| # | 项 | 决策 | 理由 |
|---|---|---|---|
| 1 | BQ25792 STAT/INT 未接 | 保持 | 充电状态可经 I²C 寄存器读取并在 OLED 显示；省 2 个 GPIO 与 2 个上拉 |
| 2 | 电池反接保护 | 结构解决 | 串 MOSFET 会增加 20–30 mΩ 与成本；J9 改用带防呆插头/明确线序 |
| 3 | C81 的 C2980800 采购码 | 文档替代 | `replace` 因符号外框 17 vs 21 被拒；`add` 无法绑定 device（MISSDEVICE）。
下单用 **C15850**（同 MPN CL21A106KAYNNNE），已在 BOM.md 列明 |
| 4 | ESP32/OLED/蜂鸣器/编码器 C99 内部码 | 文档替代 | 属 EDA/JLC 内部编号；换码需换 device 且可能破坏绑定，BOM.md 给出检索名与参考价 |
| 5 | 4.7 pF（C161179）缺货 | 文档替代 | 同规格 4.7 pF 50 V C0G 0603 在售型号可直替 |

---

## 5. 手册逐项核对（最终值）

| 器件 | 核对点 | 依据 | 结论 |
|---|---|---|---|
| BQ25792 | PROG 10.5 kΩ = 3S/1.5 MHz/1 A | 表 9-1/9-2 | ✔ |
| BQ25792 | BAT=22/23、SW1=28、SW2=26、BTST1=4、BTST2=19、SYS=25、SDRV=24、PMID=29 | 表 7-1 | ✔ |
| BQ25792 | VAC1/2 接 VBUS、ACDRV 接地、CE# 接地、SDRV 1 nF | 表 7-1 | ✔ |
| CH224Q | CFG1 24 kΩ → 12 V | CH224 手册表 5-1 | ✔ |
| BQ77915 | VC4/VC5 短接 VC3；CCFG=GND=3S | §11、表 9-7 | ✔ |
| BQ77915 | SRP/SRN 100 Ω+100 nF；R43 10 mΩ | §9.2 | ✔ 6 A/12 A |
| BQ77915 | CBI=GND 使能均衡；RIN 100 Ω | §9.3.4 | ✔ ≈20 mA |
| BQ77915 | CTRC/CTRD 10 MΩ 到 VSS = ENABLED | §9.3.11 | ✔ |
| TPS562201 | 0.768×(1+56/10)=5.07 V；EN 绝对最大 17 V | 手册 | ✔ |
| AMS1117 | 5.07→3.3 V，压差 1.77 V | 手册 | ✔ |
| AO3407 | VGS ±20 V（TWGMC），VDS −30 V | 厂商手册 | ✔ Q1/Q11 最坏 −12.6 V |
| ESP32-C3 | EN RC 10 k+1 µF；IO0/IO3 ADC；GPIO8/9 strapping | MINI-1 手册 | ✔ 已避开 GPIO8 |
| Si5351A | 1/7=VDD/VDDO、4/5=SCL/SDA、10=CLK0 | 引脚表 | ✔ |
| UCC27517 | VDD 4.5–18 V；阈值 2.2/1.2 V 与 VDD 无关 | §9.3.3 | ✔ |
| IRF510 | VDS 100 V、VGS ±20 V、12 V 栅驱动 | 手册 | ✔ |
| TPS552872 | CDC 悬空、MODE=VCC、DITH=GND、CC# 悬空 | §7.3 | ✔ |
| LPF | 插损 0.71–0.81 dB；2f −49 dB；3f −77 dB | `lpf_calc.py` | ✔ |
| L5∥C26 | 3.559 MHz | 1/(2π√LC) | ✔ |

---

## 6. 最终复验（独立新会话）

| 检查 | 结果 |
|---|---|
| 6 页 DRC | **0 / 0 / 0 / 0 / 0 / 0** |
| 位号 / 网络 | **171 / 101** |
| 引脚（总 / 已连 / NC） | **538 / 494 / 44** |
| 单脚网络 | **0** |
| D10 | K=`+3V3`，A=`BZ_N` |
| ENC_A | ENC1.1、C51.2、R31.1、U3.13（U3.22=NC） |
| KEY_PA_MCU | R25.1、U3.30、R91.2（R25=1 k，R91=4.7 k） |
| SYS_C | Q11.2、R47.1、C47.1、U11.25、C68/C69/C70 |
| ANT_3V5 | L4.2、J7.5（D7 已删） |
| R40/R41/R42 | 100 Ω |
| HS1 / D7 | 已从工程删除 |
| BOM | **74 行 / 171 位号**，全部有价 |
| 电子料 | **¥120.56/板**（10–100 档） |

---

## 7. 本轮清理的旧文档/数据

删除：`AUDIT.md`（29 轮历史）、`PRE-LAYOUT-FINAL-CHECK.md`、`LAYOUT-CHECK-R1.md`、
`DATASHEET-PIN-VERIFY.md`、`VSWR-COUPLER.md`、`MAGNETIC-SOURCING.md`、`P1-REWORK-PLAN.md`、
`P3-MCU-design.md`、`P5-topology.md`、`netlist-P1..P7.json`、`NETLIST-V1.0.json`、
`_work/`、`_archive/`、各轮渲染图（含 P6_PA_144 / P7_Antenna 等已删页面）。

保留并加「v1.0 适用性」横幅：`RF-CALC.md`、`DATASHEET-VERIFY-V2.md`、`SELECTION-V2.md`、
`BMS-SELECTION.md`、`POWER-SOURCE-COMPARISON.md`、`ANTENNA-SELECTION.md`、`ANSYS-SIM.md`、
`SCHEMATIC-STYLE.md`。第二轮另删除 `P1-BMS-DATASHEET-CHECK.md`（含 33 Ω/SYS 不接负载等旧值，
已被本文件 §5 与设计规范取代）。
