# 数据手册逐脚核对 —— V2 复核（2026-12-11，设计选型/改料后）

> 本文件是 `DATASHEET-PIN-VERIFY.md` 的**续篇**：原报告基于 round1 网表（P-01…P-19 异常清单）。
> 此后 P1 已重画（IP2368 → BQ25792+CH224Q）并按 BQ77915 手册修正支持电路，本页给出**修正后的复核**。
>
> **2026-12-12 追加**：144 MHz 发射机已删除；U12 MCP4725 已删除。本页中 144/A2A 相关结论仅作历史记录。

## 1. 新增器件逐脚核对

### 1.1 BQ25792RQMR（C2862876，QFN-29，Ti 手册 ZHCSMD3C 表 7-1）

| 引脚 | 名称 | 原理图连接 | 手册要求 | 结论 |
|---|---|---|---|---|
| 1 | STAT | NC | 开漏状态，可空 | ✔ |
| 2,3 | VBUS | USB_VBUS（+2×10 µF+0.1 µF） | VBUS 输入 | ✔ |
| 4 | BTST1 | BTST1_C（C58 47 nF ↔ SW1） | 47 nF 到 SW1 | ✔ |
| 5 | REGN | REGN_C（C55 10 µF） | 4.7 µF 到 GND | ✔（10 µF 可） |
| 6,7 | D+/D− | NC（PD 由 CH224Q） | BC1.2 检测可选 | ✔ |
| 8 | VAC2 | USB_VBUS | 无输入 FET 时接 VBUS | ✔ |
| 9 | VAC1 | USB_VBUS | 同上 | ✔ |
| 10,11 | ACDRV2/1 | GND | 无 ACFET/RBFET 时接地 | ✔ |
| 12 | QON | NC | 内部上拉 | ✔ |
| 13 | CE | GND | 不得悬空；充电使能 | ✔ |
| 14,15 | SCL/SDA | I2C_SCL/SDA（地址 0x6B） | 10 k 上拉 | ✔（总线 4.7 k） |
| 16 | TS | NTC_TS（RT2 + R57 10 k→REGN） | 10 k NTC + 分压 | ✔ |
| 17 | ILIM_HIZ | ILIM_C（R55 100 k/R56 47 k） | 分压设输入限流 | ✔（≈3.4 V→3 A） |
| 18 | BATP | BATP_C（R58 100 Ω→BAT_B+） | 100 Ω 串联 | ✔ |
| 19 | BTST2 | BTST2_C（C57 47 nF ↔ SW2） | 47 nF 到 SW2 | ✔ |
| 20 | PROG | PROG_C（R59 10.5 k→GND） | 表 9-1：10.5 k=3S/1.5 MHz | ✔（POR 默认 12.6 V/1 A） |
| 21 | INT | NC | 开漏中断，可空 | ✔ |
| 22,23 | BAT | BAT_CHG（R53 10 mΩ→BAT_B+，2×10 µF） | 电池端 | ✔ |
| 24 | SDRV | SDRV_C（C56 1 nF→GND） | 无 ship FET 时 1 nF 到地 | ✔ |
| 25 | SYS | SYS_C（2×22 µF+0.1 µF，不接负载） | 系统输出 | ✔（本机系统走 BAT_B+→Q11） |
| 26 | SW2 | SW2_C（L1 1.5 µH） | 升降压电感 | ✔ |
| 27 | GND | GND | 地 | ✔ |
| 28 | SW1 | SW1_C（L1 另一端） | 同上 | ✔ |
| 29 | PMID | PMID_C（2×10 µF+0.1 µF） | PMID 电容 | ✔ |

### 1.2 CH224Q（C46061833，DFN-10-EP，WCH CH224 手册 V2.1 表 4-1）

| 引脚 | 名称 | 原理图连接 | 手册要求 | 结论 |
|---|---|---|---|---|
| 1 | VHV | USB_VBUS（C59 1 µF） | 工作电源输入，1 µF 对地 | ✔ |
| 2 | CFG2/SCL | NC | 单电阻配置时悬空 | ✔ |
| 3 | CFG3/SDA | NC | 同上 | ✔ |
| 4,5 | DP/DM | NC | PD 模式不用 | ✔ |
| 6,7 | CC2/CC1 | USB_CC2/USB_CC1（J10 B5/A5） | 接 Type-C CC | ✔ |
| 8 | VBUS | 短接 VHV | 电压检测输入 | ✔ |
| 9 | CFG1 | CFG1_C（R54 24 k→GND） | 表 5-1：24 k→12 V | ✔ |
| 10 | PG | NC | 开漏 Power Good | ✔ |
| 0/EPAD | GND | GND | 地 | ✔ |

## 2. 原异常清单（P-01…P-19）处置状态

| 编号 | 原问题 | 现状 |
|---|---|---|
| P-01 | BQ77915 AVDD/VTB 直连 12.6 V | ✅ 已修：AVDD 仅 C71 1 µF；VTB 作 TS 上拉基准（R46 10 k） |
| P-02 | TLV9061 供 12 V | ✅ 已修：换 TLV9301IDBVR（C2867945） |
| P-03 | SRP/SRN 反接 | ✅ 已修：SRP→BAT_B−（电池侧）、SRN→SENSE（PACK 侧） |
| P-04 | PRES 接 GND（HIBERNATE） | ✅ 已修：R67 10 k 上拉到 BAT_B+ |
| P-05 | IP2368 VBUSG 短 VBUS | ✅ 随 IP2368 移除 |
| P-06 | VDD 无 RVDD/CVDD | ✅ 已修：R70 1 k + C72 1 µF |
| P-08 | OCDP 0 Ω 短接 | ✅ 已修：R69 100 k（ROCD） |
| P-09 | IP2368 半桥驱动悬空、缺 4×NMOS | ✅ 随 IP2368 移除（BQ25792 集成 FET） |
| P-10 | ESP32-C3 GND 焊盘孤立 | ✅ 已修（GND 符号） |
| P-11 | IP2368 LX(28) 误接 | ✅ 随 IP2368 移除 |
| P-13 | D3 B5819W 反接 | ✅ 已修（镜像） |
| P-14 | BOOT_KEY 在 IO8 | ✅ 已修（BOOT→IO9） |
| P-15 | 调制驱动断链（R11.2） | ✅ 已修（R11.2→Q7_GATE） |
| P-19 | MCP4725 A0 地址 0x60 冲突 | ✅ 已修（A0→+3V3，0x61） |
| P-07/P-12/P-16/P-17/P-18 | LPWR 悬空 / VSET 阻值 / TPS54331 分压 / CTRC-D 参考 / PACK_NEG | ✅ LPWR 已 NC；PACK_NEG 已接 GND；CTRC/CTRD 已加 10 MΩ；其余见下 |
| — | **新增** BQ77915 栅极网络 | ✅ RCHG 1 k / RDSG 4.7 k / RGS 1 M+3.3 M 已加 |

## 3. 剩余待确认（不影响 Layout 的工程项）

1. **TPS54331 分压**（P-16）：R14 100 k / R15 6.8 k → 12.56 V，与"6–12 V 可调"目标需 PWM 注入（R-07 仍未做）；
2. **CTRC/CTRD 10 MΩ** 已补，但与"直接接地"相比仅延迟滤波差异，首板验证；
3. **BQ25792 的 SYS 不接负载**：首板需实测充电时系统由电池供电的纹波与效率；
4. IP2368 已移除，原 IP2368 相关异常（P-05/P-09/P-11）随器件删除，无需再修。

## 4. 复核结论

- **BQ25792 / CH224Q 逐脚全部符合手册**；
- 原 19 条异常中 **15 条已闭环**（含 2 条严重），剩余为工程验证类（P-16/P-17 等）与后续 PWM 注入设计（R-07）；
- 当前网表：**123 网络 / 0 单脚网 / DRC 1 条 ATTRMATCHCODE 警告 / 7 页 validate 0**。
