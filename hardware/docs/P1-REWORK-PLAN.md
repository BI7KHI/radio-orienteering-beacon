# P1（BMS / PD 充电）重画方案

> 依据：`SELECTION-V2.md`（选型）、**BQ25792 数据手册表 7-1（RQM 29 脚，本文件已按原表核对）**、CH224 手册 §4–5、`SCHEMATIC-STYLE.md`
> 目标：用 **BQ25792RQMR（C2862876）+ CH224Q（C46061833）** 替换停售的 IP2368（U11），并消除 P-05/P-09/P-11 类缺陷
> 版本：V1.1（修正 BQ25792 引脚号）　日期：2026-12-11

## 1. 拆除清单

| 位号 | 器件 | 处理 |
|---|---|---|
| U11 | IP2368（QFN-48） | 拆除 |
| L1 | 10 µH（IP2368 电感） | 拆除（改用 2.2 µH，复用位号 L1） |
| C50 | 1 µF（VCC5V） | 拆除 |
| R49/R50/R51/R52 | 9.1 k / 10 k / 1 k / 7.5 k（BAT_NUM/VSET/ISET_MODE/ISET） | 拆除 |
| C43–C49 | IP2368 外周电容 | 逐个复用：VBUS→输入电容、BAT 端→电池电容，其余拆除 |

> 拆后悬空网络（`CHARGE_OUT`、`VCC5V`、`BATNUM_CFG`、`VSET_CFG`、`ISET_CFG`、`ISETMODE_CFG`、`$7N1832` 等）必须同轮重连。

## 2. 新增器件（立创在售，2026-12-11 核价）

| 位号 | 器件 | LCSC | 封装 | 数量 | 说明 |
|---|---|---|---|---|---|
| U11（复用） | **BQ25792RQMR** | C2862876 | QFN-29 4×4 | 1 | 充电主控，库存 5609 |
| U13 | **CH224Q** | C46061833 | DFN-10-EP 2×2 | 1 | PD 受电，CFG1=24 kΩ→12 V |
| L1（复用） | 2.2 µH 6×6（Isat ≥6 A） | C42429271（ZNR6028ST2R2M，库存 65）/ C18199445（YSPIT0660A-2R2M，库存 353） | 6×6 | 1 | 下单前复核库存 |
| R53 | **10 mΩ** 1% 1206 | **C601097** | 1206 | 1 | 电池电流采样 |
| R54 | **24 kΩ** 0603 | **C144677** | 0603 | 1 | CH224Q CFG1→GND |
| R55 | 100 kΩ 0603 | C25803 | 0603 | 1 | ILIM_HIZ 上臂 |
| R56 | 47 kΩ 0603 | C844929 | 0603 | 1 | ILIM_HIZ 下臂（3.4 V→3 A） |
| R57 | 10 kΩ 0603 | C25804 | 0603 | 1 | TS 上拉（REGN→TS） |
| R58 | 100 Ω 0603 | 现有 150Ω/36Ω 之外新选（或 C328338 150 Ω 改值） | 0603 | 1 | BATP 串联（手册要求 100 Ω） |
| C55 | 4.7 µF（用 10 µF 0805 可） | C15850 | 0805 | 1 | REGN |
| C56/C57 | 47 nF 0603 | 需取 47 nF 料号（如 `CL10B473`） | 0603 | 2 | BTST1/BTST2 |
| C58 | 1 nF 0402（SDRV 到 GND） | — | 0402 | 1 | 不装 ship FET 时手册要求 |
| C59 | 1 µF 0603 | C15849 | 0603 | 1 | CH224Q VHV |
| C60–C67 | 10 µF 0805 ×6 + 0.1 µF 0603 ×3 | C15850 / C14663 | 0805/0603 | 9 | VBUS 2×10 µF、PMID 2×10 µF、BAT 2×10 µF、SYS 2×22 µF（用 C45783 顶替 5×10 µF，见 §7） |

## 3. BQ25792 引脚连接（表 7-1 原表核对）

| 引脚 | 名称 | 连接到 | 说明 |
|---|---|---|---|
| 1 | STAT | NC（可留测试点） | 开漏状态，可选 LED |
| 2,3 | VBUS | `USB_VBUS`（CH224Q 受电后 12 V 轨）；2×10 µF + 0.1 µF 到 GND | 输入 |
| 4 | BTST1 | C56 47 nF → SW1 | |
| 5 | REGN | C55 4.7/10 µF → GND | 内部 LDO |
| 6,7 | D+/D- | **NC**（PD 由 CH224Q；避免与 MCU USB 抢线） | |
| 8 | VAC2 | **接 VBUS**（手册：无 ACFET2/RBFET2 时接 VBUS） | 单输入 |
| 9 | VAC1 | **接 VBUS**（无 ACFET1/RBFET1） | 单输入 |
| 10 | ACDRV2 | **GND** | 无输入 FET |
| 11 | ACDRV1 | **GND** | 无输入 FET |
| 12 | QON | NC（内部上拉） | |
| 13 | CE | **GND**（EN_CHG=1 时充电使能） | 不得悬空 |
| 14 | SCL | `I2C_SCL`（4.7 kΩ 上拉，地址 0x6B） | |
| 15 | SDA | `I2C_SDA` | |
| 16 | TS | `NTC_TS`（RT2 10 kΩ NTC 对地）+ R57 10 kΩ → REGN | 复用现有 NTC |
| 17 | ILIM_HIZ | R55/R56 分压（REGN→GND，中点 ≈3.4 V） | 3 A 输入限流 |
| 18 | BATP | R58 100 Ω → `BAT_B+` | 电压采样 |
| 19 | BTST2 | C57 47 nF → SW2 | |
| 20 | PROG | R → GND（POR 默认：开关频率/充电档） | 需按手册 PROG 表选值 |
| 21 | INT | NC（无空闲 GPIO） | |
| 22,23 | BAT | R53 10 mΩ → `BAT_B+`；2×10 µF 到 GND | 电池侧 |
| 24 | SDRV | C58 1 nF → GND（不装 ship FET） | 手册明确要求 |
| 25 | SYS | 2×22 µF + 0.1 µF → GND（**不接负载**，系统仍走 BAT_B+→Q11） | |
| 26 | SW2 | L1 一端 | |
| 27 | GND | GND | |
| 28 | SW1 | L1 另一端 | |
| 29 | PMID | 2×10 µF + 0.1 µF → GND | |
| EPAD | GND | GND（散热铺铜） | |

## 4. CH224Q（DFN-10-EP）连接

| 引脚 | 名称 | 连接 |
|---|---|---|
| 0/EPAD | GND | GND |
| 1 | VHV | `USB_VBUS`；C59 1 µF → GND（耐压 ≥25 V） |
| 2 | CFG2/SCL | NC（单电阻配置） |
| 3 | CFG3/SDA | NC |
| 4 | DP | NC |
| 5 | DM | NC |
| 6 | CC2 | `USB_CC2`（J10.B5） |
| 7 | CC1 | `USB_CC1`（J10.A5） |
| 8 | VBUS | 短接至 VHV |
| 9 | CFG1 | R54 **24 kΩ** → GND（请求 12 V） |
| 10 | PG | NC（可选 LED） |

## 5. J10 / MCU USB 隔离

1. 删除 J10.A6/A7 与 `USB_DP/USB_DM` 的连接，J10.A6/A7 标 **No-Connect**；
2. 保留 `USB1 → R26/R27(22 Ω) → MCU IO19/IO18` 路径；
3. 删除 IP2368 的 DP/DM 后，`USB_DP/DM` 只剩 MCU 与 USB1 两点。

## 6. 落图与验收

1. 只开 P1 取全页元件/引脚坐标快照；
2. 按 §1 拆除 → §2 放置（U11 在原 U11 区域、U13 靠 J10）→ §3/§4 逐脚接线（正交，禁斜线）；
3. 补每页说明块（标题 + 公式 + 版本），符合 `SCHEMATIC-STYLE.md` §5.1；
4. 复验：`getNetlist`（USB_VBUS/BAT_B+/I2C/NTC_TS/GND）→ DRC → 7 页 validate → 渲染 R1–R9；
5. 更新 BOM/BUDGET（V1.3）与 `DATASHEET-PIN-VERIFY.md`（补 BQ25792/CH224Q 逐脚表）。

## 7. 风险

| 风险 | 说明 | 缓解 |
|---|---|---|
| 固件依赖 | BQ25792 默认档非 3S，需 I²C 写 CELL=3S、VREG=12.6 V、ICHG | 固件上电初始化；OLED 显示充电状态 |
| 2.2 µH 库存少 | 候选 65/353 只 | 下单前复核；备选 4.7 µH 降频 |
| SYS 不接负载 | 系统仍由 BAT_B+→Q11 供电 | 首板实测；如需功率路径再引出 SYS |
| SYS 电容 5×10 µF | 按手册推荐会占面积 | 用 2×22 µF 等效替代（等效容值接近），Layout 时靠近 IC |
| 省 ACFET/BATFET | 依赖 POR 自动检测与 ACDRV 接地 | 首板实测；VAC1/VAC2 都接 VBUS |
| 热设计 | 3 A 充电、QFN-29 4×4 | 铺铜 + TS 温控 + I²C 限流回折 |
