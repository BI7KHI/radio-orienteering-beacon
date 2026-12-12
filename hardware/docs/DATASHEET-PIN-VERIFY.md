# 数据手册库与引脚核对报告（ARDF 无线电测向信标）

> **注意（V2.0，2026-12-12）**：144 MHz 链路已删除，本文件中 **2SC3357 / BD139 / TLV9301 / MCP4725** 等器件的核对仅作历史参考；现行器件以 `DATASHEET-VERIFY-V2.md` 为准。

- 生成时间：2026-12-11（Asia/Shanghai）
- 数据来源：`assets/datasheet/_manifest.json`（22 份 PDF，全部经 `%PDF` 头 + PyMuPDF 页数 + SHA-256 校验）；
  原理图网表：`hardware/docs/_work/_nets_round1.json`（110 个网络，179 个器件）；
  BOM：`hardware/bom/ARDF-Beacon-HW_BOM.csv`（UTF-16 / Tab 分隔，84 行）；
  原理图符号引脚表：由 7 份 `hardware/eda/ARDF-Beacon-HW/sch/Schematic1/P*_*.esch2` 的 SYMBOL 文档解析（只读，未修改任何 .esch2、未启动 LCEDA 编辑器）。
- 核对口径：网表中的 `REF.PIN` 为**器件引脚号（=封装引脚号）**；本次把每个引脚号与数据手册 pin function 表逐条比对，
  并把网表中的**符号引脚名**（如 `S/G/D`、`B/C/E`、`K/A`、`SRP/SRN`）一并交叉核对，避免只凭编号误判。
- 本报告只读工程、只在 `hardware/docs/DATASHEET-PIN-VERIFY.md` 落盘。

## 0. 结论摘要

- **数据手册库**：22 份（原有 13 + **新增 9**：MCP4725、BQ77915、IP2368、S8050、BAT54S、B5819W、B340A、SMBJ15A、TLV9301）；原厂直链 1 份失效（injoinic 旧链 → 改用同厂中文镜像），其余均为原厂/原厂代理 PDF，SHA-256 已登记。`_manifest.json` 13 → 22 条，既有条目未改动。
- **引脚核对**：19 类器件（含 22 个位号）逐脚比对完成。**11 类器件全对**；另有 **19 条异常**（4 严重 / 6 高 / 3 中 / 1 低-中 / 5 提示）。
- **动态跟踪**：核对期间其他协作者仍在改图（网表已更新到 `_nets_round5.json`，01:12）。截至 round5：**已修复 3 条（P-02 U7 换型、P-10 ESP32 地、P-14 BOOT_KEY 换脚）**，新增 1 条 I²C 地址提示（P-19），**仍待处理 16 条（2 严重 / 6 高 / 3 中 / 1 低-中 / 4 提示）**。详见第 5 节。
- **round1 基线的 4 条“严重”**：
  1. **P-01** BQ77915 的 AVDD、VTB 直接接 3S 电池正（12.6 V），而两者绝对最大只有 3.6 V → 芯片损坏（**round5 仍在**）；
  2. **P-02** TLV9061（Vmax 5.5 V）供电在 +12 V → 芯片损坏（**round5 已换 TLV9301IDBVR 修复**）；
  3. **P-10** ESP32-C3-MINI-1 全部 22 个 GND 焊盘落在孤立网 `$2N2293`，模块地未接整板地（**round5 已修复**）；
  4. **P-18** BMS 保护 MOS 输出 `PACK_NEG`（`$7N1832`）未接 GND，电池负端到系统地无通路（**round5 仍在**）。
- 其余高危集中在充电链路：IP2368 的 **H 桥功率级完全未接（P-09）**、VBUSG 被短到 VBUS（P-05）、LX 误接到升降压电感节点（P-11）、B5819W 反向隔离二极管接反（P-13）、BQ77915 SRP/SRN 采样极性反（P-03）、PRES 接地使芯片停在 HIBERNATE（P-04）。全部在 round5 仍存在。

## 1. 数据手册清单（22 份，新增 9 份）

| # | 文件名 | 版本 / 日期 | 页数 | SHA-256(前16) | 来源 URL | 状态 |
|---|---|---|---|---|---|---|
| 1 | `ESP32-C3_series_datasheet.pdf` | Version 2.5 | 78 | `fede706c39ce663c` | https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf | 既有 |
| 2 | `ESP32-C3-MINI-1_datasheet.pdf` | Version 2.2 | 48 | `b53790a43866afb4` | https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf | 既有 |
| 3 | `Si5351A-B-C_datasheet.pdf` | Rev. 1.3（2021-08-27） | 48 | `f3bc5285fccafa3f` | https://www.skyworksinc.com/-/media/Skyworks/SL/documents/public/data-sheets/Si5351-B.pdf | 既有 |
| 4 | `IRF510_datasheet.pdf` | S21-0819-Rev. D（2021-08-02） | 7 | `cb34415d97792c0c` | https://www.vishay.com/docs/91015/irf510.pdf | 既有 |
| 5 | `UCC27517_datasheet.pdf` | SLUSAY4D（2014-12） | 37 | `6b7b8c088746010d` | https://www.ti.com/lit/ds/symlink/ucc27517.pdf | 既有 |
| 6 | `BD139_datasheet.pdf` | Rev 5（2008-05） | 9 | `9a72cdfa334700b8` | https://www.st.com/resource/en/datasheet/bd139.pdf | 既有 |
| 7 | `TPS562201_datasheet.pdf` | SLVSD91D（2024-09 修订） | 28 | `5f579534dfa90c95` | https://www.ti.com/lit/ds/symlink/tps562201.pdf | 既有 |
| 8 | `AMS1117_datasheet.pdf` | 文件内无版本号（DS1117） | 8 | `189a2651878a87d5` | http://www.advanced-monolithic.com/pdf/ds1117.pdf | 既有 |
| 9 | `AO3401A_datasheet.pdf` | Rev 6.1（2024-02） | 5 | `a6abd2ad26b7305d` | https://www.aosmd.com/pdfs/datasheet/AO3401.pdf | 既有 |
| 10 | `SSD1306_datasheet.pdf` | Rev 1.1（Solomon Systech） | 65 | `d55f875357de96d8` | https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf | 既有 |
| 11 | `TLV9061_datasheet.pdf` | SBOS839N（2026-07 修订） | 99 | `886beb416b9396ae` | https://www.ti.com/lit/ds/symlink/tlv9061.pdf | 既有 |
| 12 | `TLV9301_datasheet.pdf` | SBOS941D（2019-02，2021-08 修订；U7 现行型号） | 61 | `5c041cedbc0d10af` | https://www.ti.com/lit/ds/symlink/tlv9301.pdf | **新增** |
| 13 | `2SC3357_datasheet.pdf` | Rev 2022A2 | 4 | `45f907d7355b244d` | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6166/2SC3357.pdf | 既有 |
| 14 | `TPS54331_datasheet.pdf` | ZHCSM88H / SLVS839（2023-10 修订，中文版） | 40 | `09e72055a8dc2cd0` | https://www.ti.com.cn/cn/lit/ds/symlink/tps54331.pdf | 既有 |
| 15 | `MCP4725_datasheet.pdf` | DS22039D（2009，Microchip 原版） | 50 | `746d95dfdaaf0a9d` | https://ww1.microchip.com/downloads/en/DeviceDoc/22039d.pdf | **新增** |
| 16 | `BQ77915_datasheet.pdf` | SLUSCU0L（2018-03，2023-08 修订） | 56 | `b4c3be4ca64c0bd0` | https://www.ti.com/lit/ds/symlink/bq77915.pdf | **新增** |
| 17 | `IP2368_datasheet.pdf` | Version 1.2（21 页中文版，含引脚表/配置表/应用图） | 21 | `19c5b5a875e85084` | https://www.chipsourcetek.com/DataSheet/IP2368.pdf | **新增** |
| 18 | `S8050_datasheet.pdf` | QW-R201-013.E（2021，UTC；**TO-92 封装**） | 4 | `38460f1b524d6b02` | https://www.unisonic.com.tw/datasheet/S8050.pdf | **新增** |
| 19 | `BAT54S_datasheet.pdf` | Doc.USBAT54/A/C/S（2022-10，Good-Ark） | 3 | `cbf39c069c64da6b` | https://goodarksemi.com/docs/datasheets/schottky_diodes/BAT54-A-C-S.pdf | **新增** |
| 20 | `B5819W_datasheet.pdf` | 文件内无版本号（JSCJ B5817W-5819W） | 4 | `45d554174bb6b21b` | https://www.jscj-elec.com/pdf/b1593bd4bb440b1c04ffde24c56c5f0b.pdf | **新增** |
| 21 | `B340A_datasheet.pdf` | DS30891 Rev. 20-2（2026-10，Diodes Inc. B320A–B360A） | 7 | `1e56d67e7ebfbbd7` | https://www.diodes.com/assets/Datasheets/B320A_B360A.pdf | **新增** |
| 22 | `SMBJ15A_datasheet.pdf` | SMBJ-Q Series Version V4（2024，Liown） | 5 | `a22ee78c426a9576` | https://www.liownsemi.com/upload/file/contents/2025/05/68240eba5655b.pdf | **新增** |

**下载/校验说明**

- 9 份新增 PDF 均通过 `%PDF` 头 + PyMuPDF 打开 + 页数 + SHA-256 三重校验后才写入 `assets/datasheet/`，并已追加进 `_manifest.json`（13 → 22 条，既有 13 条全部复算 SHA-256，与清单一致，未删除/覆盖任何既有条目）。
- 其中 `TLV9301_datasheet.pdf` 是为跟踪最新原理图而补：第 11 轮修复已把 U7 从 TLV9061（Vmax 5.5 V）换成 **TLV9301IDBVR**（4.5–40 V，SOT-23-5），本库随之补入手册并按 DBV 引脚表核对。
- 失败与绕行：
  1. `injoinic.com` 旧直链 `wwwroot/uploads/files/20250417/4b8111c0….pdf` 现返回其新版单页应用 HTML（`Content-Type: text/html`，2642 B），已改用同厂中文版镜像 `chipsourcetek.com/DataSheet/IP2368.pdf`（Version 1.2，引脚表与配置表齐全）。
  2. `diodes.com` 在抓取时 TLS 证书已过期（`CERTIFICATE_VERIFY_FAILED`），B340A 用关闭证书校验的方式从其官方 `B320A_B360A.pdf` 取得；内容校验不受影响，但**说明来源时刻的证书状态异常**。
  3. `vishay.com/docs/85658/bat54*.pdf`、`88393/smbj.pdf`、`88713/b340a.pdf` 均 HTTP 404；改用 Good-Ark（BAT54S）、Liown（SMBJ-Q）、Diodes（B340A）等厂商原版。
- 仍未取到（不属必取项）：EC1106S 旋转编码器、有源蜂鸣器、0.96" OLED 模组的**模组级**手册（`SSD1306_datasheet.pdf` 为驱动 IC 手册，可覆盖 OLED 玻璃/驱动，模组排针定义按 `hardware/docs/P3-MCU-design.md` 与符号核对）。

## 2. 逐器件引脚核对

图例：**OK** = 网与手册 pin function 一致；**异常** = 与手册矛盾（严重度见第 3 节）；`(none)` = 网表中该引脚悬空/标记 No-Connect。

### 2.1 U1 TPS562201DDCR（SOT-23-6，5 V 降压）〈TPS562201_datasheet.pdf，Table 4-1〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | GND（低边 MOS 源/控制地） | GND | OK |
| 2 | SW（开关节点） | SW_5V → L20 → +5V | OK |
| 3 | VIN（4.5–17 V 输入） | +12V | OK |
| 4 | VFB（0.768 V 反馈） | FB_5V（R1 56k / R2 10k 分压 → 5.07 V） | OK |
| 5 | EN（高电平使能，须上拉） | +12V（直接上拉使能） | OK |
| 6 | VBST（自举，需 0.1 µF 到 SW） | BST_5V（C6 0.1 µF↔SW_5V） | OK |

### 2.2 U2 AMS1117-3.3（SOT-223，3.3 V LDO）〈AMS1117_datasheet.pdf，Pin Connections〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | Ground / Adjust | GND | OK |
| 2 | VOUT | +3V3 | OK |
| 3 | VIN（≤15 V） | +5V | OK |
| 4 | TAB = VOUT | +3V3 | OK（散热片即输出） |

### 2.3 U4 Si5351A-B04849（MSOP-10 时钟源）〈Si5351A-B-C_datasheet.pdf，Table 20〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | VDD（核心电源） | +3V3 | OK |
| 2 | XA（晶振输入） | XA_25M → Y1.1 | OK |
| 3 | XB（晶振输入） | XB_25M → Y1.3 | OK |
| 4 | SCL（I²C 时钟） | I2C_SCL | OK |
| 5 | SDA（I²C 数据） | I2C_SDA | OK |
| 6 | CLK2（输出） | (none) | OK（未用输出悬空，手册允许） |
| 7 | VDDO（输出级电源） | +3V3 | OK |
| 8 | GND | GND | OK |
| 9 | CLK1（输出） | CLK_144 → J3 / L13 | OK |
| 10 | CLK0（输出） | CLK_3V5 → J1 / U6.IN+ | OK |

### 2.4 U5 TPS54331DRG4（SOIC-8，+PA35V 降压）〈TPS54331_datasheet.pdf，表 5-1〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | BOOT（自举，0.1 µF 到 PH） | BOOT_35（C17 ↔ PH_35） | OK |
| 2 | VIN（3.5–28 V） | +12V | OK |
| 3 | EN（低电平禁用；悬空即使能） | +12V | OK |
| 4 | SS（软启动电容） | SS_35（C18 15 nF→GND） | OK |
| 5 | VSENSE（0.8 V 反馈，反相节点） | FB_35（R14/R15 分压） | OK（引脚对；分压比见 P-12） |
| 6 | COMP（误差放大器输出/补偿） | COMP_35（R6 10k + C24 3.3 nF） | OK |
| 7 | GND | GND | OK |
| 8 | PH（高边 MOS 源） | PH_35（L2 + D6 续流） | OK |

### 2.5 U6 UCC27517AQDBVRQ1（SOT-23-5，3.5 MHz 栅驱动）〈UCC27517_datasheet.pdf，Pin Functions – UCC27517〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | VDD（4.5–18 V） | +12V | OK |
| 2 | GND | GND | OK |
| 3 | IN+（同相输入） | CLK_3V5（Si5351 CLK0） | OK |
| 4 | IN−（反相输入；非反相用须接 GND） | GND | OK（正确取非反相） |
| 5 | OUT | DRV_OUT → R16 → IRF510 栅极 | OK |

### 2.6 U7 144 MHz AM 调制环路运放（round1 基线：TLV9061IDPWR；round5 现行：TLV9301IDBVR）

round1 基线是 TLV9061IDPWR（DPW/X2SON，SBOS839N：供电 **1.8–5.5 V**，1=OUT、2=IN−、3=V−、4=IN+、5=V+）；最新 round5 已换为 TLV9301IDBVR（DBV/SOT-23-5，SBOS941D：供电 **4.5–40 V**，1=OUT、2=V−、3=IN+、4=IN−、5=V+）。两版接法一致，仅 2/4 脚功能互换。

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | OUT（两版相同） | MOD_DRV → R11 | OK |
| 2（round1 TLV9061） | IN−（反相输入） | MOD_FB（R9/R10/R11/C42） | OK |
| 3（round1 TLV9061） | V−（负电源/地） | GND | OK |
| 4（round1 TLV9061） | IN+（同相输入） | TONE_1K（MCP4725 VOUT） | OK |
| 5（round1 TLV9061） | V+（**1.8–5.5 V**） | +12V | **异常 P-02（严重，round1）**：超绝对最大 |
| 2（round5 TLV9301） | V− | GND | OK（round5 已重排） |
| 3（round5 TLV9301） | IN+ | TONE_1K | OK |
| 4（round5 TLV9301） | IN− | MOD_FB | OK |
| 5（两版相同） | V+（TLV9301：4.5–40 V） | +12V | OK（round5 起 P-02 解除） |

### 2.7 U8 / U9 TLV9061IDCKR（SC70/DCK-5，驻波检测缓冲）〈TLV9061_datasheet.pdf，Table 5-1 SC70 列〉

DCK(SC70) 引脚定义：1=IN+、2=V−、3=IN−、4=OUT、5=V+。U8/U9 接法相同（正向/反向各一）。

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | +IN | FWD_DET（U8）/ REV_DET（U9） | OK |
| 2 | V− | GND | OK |
| 3 | −IN | ADC_VSWR_FWD（U8）/ ADC_VSWR_REV（U9） | OK（与 OUT 短接=单位增益缓冲） |
| 4 | OUT | ADC_VSWR_FWD / ADC_VSWR_REV → U3 ADC | OK |
| 5 | V+（1.8–5.5 V） | +3V3 | OK |

### 2.8 U12 MCP4725A1T-E/CH（SOT-23-6，1 kHz 音调 DAC）〈MCP4725_datasheet.pdf，§3/Table 3-1，SOT-23-6〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | VOUT（DAC 输出） | TONE_1K → U7 IN+ / U3.IO1 | OK |
| 2 | VSS（地） | GND | OK |
| 3 | VDD（2.7–5.5 V，兼基准） | +3V3 | OK |
| 4 | SDA（I²C 数据） | I2C_SDA | OK |
| 5 | SCL（I2C 时钟） | I2C_SCL | OK |
| 6 | A0（地址选择，接 VDD/VSS） | GND（地址 0x60） | OK |

### 2.9 U10 BQ7791500PWR（TSSOP-24，3S 锂电一次保护）〈BQ77915_datasheet.pdf，Table 7-1 / §8〉

手册要点：AVDD、VTB、OCDP 的绝对最大均为 3.6 V；AVDD 仅可接电容；VTB 为热敏偏置**输出**；PRES 拉高=NORMAL，悬空=HIBERNATE；CBI 拉低=启用均衡。

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | VDD（供电，≤36 V） | BAT_B+ | OK |
| 2 | AVDD（模拟电源，**仅接电容**；绝对最大 3.6 V） | BAT_B+（3S 满电 12.6 V） | **异常 P-01（严重）** |
| 3 | VC5（电芯采样） | VC3_N（R42 到 B+） | OK |
| 4 | VC4 | VC3_N | OK（3S：VC3/4/5 并接 B+，符合手册堆叠接法） |
| 5 | VC3 | VC3_N | OK |
| 6 | VC2 | VC2_N（R41） | OK |
| 7 | VC1 | VC1_N（R40） | OK |
| 8 | VC0（最低节采样） | BAT_B- | OK |
| 9 | VSS（模拟地） | BAT_B- | OK |
| 10 | SRP（**电池侧**电流采样） | SENSE（=Q9.S/R43.1，保护 MOS 侧） | **异常 P-03（高）** |
| 11 | SRN（**PACK 侧**电流采样） | BAT_B-（电池侧） | **异常 P-03（高）** |
| 12 | DSG（放电 MOS 驱动，输出） | DSG_G → Q9.G | OK |
| 13 | CHG（充电 MOS 驱动，输出） | CHG_G → Q10.G | OK |
| 14 | LD（PACK− 负载移出检测） | $7N1832（PACK_NEG） | OK（脚位对；该网未接 GND 见 P-10） |
| 15 | LPWR（HIBERNATE 通信输出；单器件应**悬空**） | GND | **异常 P-07（中）** |
| 16 | CBI（拉低=启用均衡） | GND | OK（拉低启用被动均衡） |
| 17 | OCDP（经电阻到 VSS 编程 OCD 延时） | GND（0 Ω） | **异常 P-08（低-中）** |
| 18 | TS（热敏输入） | NTC_TS（RT2 10k + R46 100k 上拉） | OK |
| 19 | VTB（热敏偏置**输出**；绝对最大 3.6 V） | BAT_B+（12.6 V） | **异常 P-01（严重）** |
| 20 | CCFG（串数配置；<10% AVDD=3 串） | GND | OK（=3 串，与 3S 设计一致） |
| 21 | CBO（单器件应悬空） | (none) | OK |
| 22 | PRES（**拉高=NORMAL**；悬空=HIBERNATE） | GND | **异常 P-04（高）** |
| 23 | CTRC（CHG/DSG 外部覆盖输入；<0.6 V(相对 VSS)=使能驱动） | GND | OK（方向正确；参考点应为 VSS，见 P-10 注） |
| 24 | CTRD（同上） | GND | OK（同上） |

### 2.10 U11 IP2368_BZ_VGLIP（QFN-48+EPAD，PD 升降压充电）〈IP2368_datasheet.pdf，第 3–4 页引脚表 / 第 17 页应用图〉

手册应用图要求：外部 H 桥 4 只 NMOS（HG1/BST1/LG1/HG2/BST2/LG2 + LX1/LX2 单电感 L=10 µH）、输入路径 NMOS Q1（VBUSG 经 100 Ω 驱动其栅极）、输入分流 R4=5 mΩ（CSP1/CSN1/VBUS_I）、电池分流 R5=5 mΩ（CSP2/CSN2）。本板只画了电感 L1 与电池分流 R48（见 P-05/P-06/P-09/P-11）。

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | NC | (none) | OK |
| 2 | LT（照明/解码脚） | (none) | OK（不用于照明，悬空） |
| 3 | NC | (none) | OK |
| 4 | LED3/IIC_INT（灯显/中断） | (none) | OK（不用灯显/中断） |
| 5 | HLED（快充指示） | (none) | OK（不用灯显） |
| 6 | NC | (none) | OK |
| 7 | NC | (none) | OK |
| 8 | VBUS（输入检测，4.5–25 V） | USB_VBUS | OK |
| 9 | VBUSG（VBUS 输入路径 NMOS **栅极驱动输出**） | USB_VBUS（与 8 脚同网） | **异常 P-05（高）** |
| 10 | VBUS_I（VBUS 电流检测） | (none) | **异常 P-06（中）** |
| 11 | AGND | GND | OK |
| 12 | VIO（内部 LDO 的 I/O 电源，应用图配 1 µF 去耦） | (none) | **异常 P-06（中）** |
| 13 | CSP1（输入电流采样正端，经 5 mΩ） | (none) | **异常 P-06（中）** |
| 14 | CSN1（输入电流采样负端） | (none) | **异常 P-06（中）** |
| 15 | PCIN（输入峰值电流采样） | (none) | **异常 P-06（中）** |
| 16 | HG1（H 桥上管驱动） | (none) | **异常 P-09（高）** |
| 17 | BST1（H 桥自举） | (none) | **异常 P-09（高）** |
| 18 | LX1（输入侧电感端） | LX_BUCK → L1.1 | OK |
| 19 | LG1（H 桥下管驱动） | (none) | **异常 P-09（高）** |
| 20 | LG2（电池侧下管驱动） | (none) | **异常 P-09（高）** |
| 21 | LX2（电池侧电感端） | LX_BOOST → L1.2 | OK |
| 22 | BST2（H 桥自举） | (none) | **异常 P-09（高）** |
| 23 | HG2（H 桥下管驱动） | (none) | **异常 P-09（高）** |
| 24 | PCON（电池端峰值电流采样） | (none) | **异常 P-09（高）** |
| 25 | CSN2（电池端平均电流采样负端=电池侧） | BAT_B+（R48 电池侧） | OK |
| 26 | CSP2（电池端电流采样正端） | CHARGE_OUT（R48 IC 侧） | OK |
| 27 | BAT（电池供电引脚） | CHARGE_OUT（与 CSP2 同网） | OK（分流电阻 R48 在 BAT 与电池之间） |
| 28 | LX（内部 5 V BUCK 电感节点，**默认悬空**） | LX_BOOST（与 LX2/L1 同网） | **异常 P-11（高）** |
| 29 | VCC5V（内部 5 V 稳压输出） | VCC5V（C50 1 µF；手册示例 2.2 µF） | OK（去耦偏小，建议 2.2 µF） |
| 30 | AGND | GND | OK |
| 31 | NC | (none) | OK |
| 32 | VCCIO（内部 3.3 V 输出，手册配 2.2 µF） | (none) | **异常 P-06（中）** |
| 33 | BAT_NUM（串数选择电阻，9.1 k=3 串） | BATNUM_CFG（R49 9.1 k→GND） | OK（=3 串，手册 RBAT_NUM 表 9.1 k→3 串） |
| 34 | FCAP（容量选择） | (none) | OK（用默认容量） |
| 35 | VSET（充满电压，RVSET≥20 k=4.40 V/节） | VSET_CFG（R50 100 k→GND） | **异常 P-12（中）** |
| 36 | ISET（1.5 A 恒流：0.2×7.5 k） | ISET_CFG（R52 7.5 k→GND） | OK（=1.5 A） |
| 37 | NTC（电池温度检测） | NTC_TS（RT2 10k B3950 + R46 100 k） | OK |
| 38 | CC2（Type-C CC2） | USB_CC2 → J10.B5 | OK |
| 39 | DPC（USB DP） | USB_DP → J10.A6 | OK |
| 40 | DMC（USB DM） | USB_DM → J10.A7 | OK |
| 41 | CC1（Type-C CC1） | USB_CC1 → J10.A5 | OK |
| 42 | LED2/IIC_SDA（I²C 数据） | I2C_SDA | OK |
| 43 | LED1/IIC_SCL（I²C 时钟） | I2C_SCL | OK |
| 44 | NC | (none) | OK |
| 45 | NC | (none) | OK |
| 46 | BAT_MODE（接地=磷酸铁锂；悬空=普通锂电） | (none) | OK（悬空=普通锂离子，与设计一致） |
| 47 | ISET_MODE（接地=ISET 设电池端电流） | ISETMODE_CFG（R51 1 k→GND） | OK（手册 RISET_MODE=1 k 一致） |
| 48 | NC | (none) | OK |
| 49 | EPAD（GND/散热地） | GND | OK |

### 2.11 U3 ESP32-C3-MINI-1-N4X（53 pad 模组）〈ESP32-C3-MINI-1_datasheet.pdf，Table 3-1 Pin Definitions〉

手册引脚定义：GND=1,2,11,14,36-53；3V3=3；EN=8；IO2=5；IO3=6；IO0=12；IO1=13；IO10=16；IO4=18；IO5=19；IO6=20；IO7=21；IO8=22；IO9=23；IO18=26；IO19=27；RXD0=30；TXD0=31；NC=4,7,9,10,15,17,24,25,28,29,32-35。

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| 1 | GND | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 2 | GND | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 3 | 3V3（电源） | +3V3 | OK |
| 4 | NC | (none) | OK（手册 NC） |
| 5 | IO2 / ADC1_CH2 | ADC_VSWR_REV | OK |
| 6 | IO3 / ADC1_CH3 | (none) | OK（未用，可悬空） |
| 7 | NC | (none) | OK（手册 NC） |
| 8 | EN（高=开，禁止悬空） | +3V3 | OK |
| 9 | NC | (none) | OK（手册 NC） |
| 10 | NC | (none) | OK（手册 NC） |
| 11 | GND | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 12 | IO0 / ADC1_CH0 | VBATT_SENSE | OK |
| 13 | IO1 / ADC1_CH1 | ADC_VSWR_FWD | OK |
| 14 | GND | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 15 | NC | (none) | OK（手册 NC） |
| 16 | IO10 | ENC_SW | OK |
| 17 | NC | (none) | OK（手册 NC） |
| 18 | IO4 / ADC1_CH4 | I2C_SDA | OK |
| 19 | IO5 / ADC2_CH0 | I2C_SCL | OK |
| 20 | IO6 | BUZZ_DRV | OK |
| 21 | IO7 | ENC_B | OK |
| 22 | IO8（strapping） | BOOT_KEY | OK（引脚功能合法）；提示：ESP32-C3 下载模式由 GPIO9 决定，此键接 IO8 无法进入下载模式，见 P-14 |
| 23 | IO9（strapping，默认弱上拉） | ENC_A | OK（外部 100 k 上拉 → 复位时为高，不误入下载模式） |
| 24 | NC | (none) | OK（手册 NC） |
| 25 | NC | (none) | OK（手册 NC） |
| 26 | IO18 / USB_D− | USB_DM | OK |
| 27 | IO19 / USB_D+ | USB_DP | OK |
| 28 | NC | (none) | OK（手册 NC） |
| 29 | NC | (none) | OK（手册 NC） |
| 30 | RXD0 / GPIO20 | USER_KEY | OK |
| 31 | TXD0 / GPIO21 | TONE_1K | OK |
| 32 | NC | (none) | OK（手册 NC） |
| 33 | NC | (none) | OK（手册 NC） |
| 34 | NC | (none) | OK（手册 NC） |
| 35 | NC | (none) | OK（手册 NC） |
| 36 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 37 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 38 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 39 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 40 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 41 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 42 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 43 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 44 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 45 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 46 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 47 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 48 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 49 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 50 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 51 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 52 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |
| 53 | GND（热焊盘组） | $2N2293 | **异常 P-10（严重）**：模块地全部落在孤立网 |

### 2.12 Q3 / Q4 / Q5 2SC3357（SOT-89，NPN：1=B 2=C 3=E）〈2SC3357_datasheet.pdf，Simplified outline(SOT-89)〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| Q3.1 | Base | Q3_BASE（L16/C33/R17/R18 反馈网络） | OK（144 MHz 振荡管） |
| Q3.2 | Collector | Q3_COLL（L17→+12V，R19 150Ω） | OK |
| Q3.3 | Emitter | Q3_EMIT（R20 36Ω→GND） | OK |
| Q4.1 | Base | FIN_BASE（C36 驱动 + R7/R8） | OK |
| Q4.2 | Collector | FIN_COLL（L8/L19→+PA144） | OK |
| Q4.3 | Emitter | FIN_E1（R30 1Ω→GND） | OK |
| Q5.1 | Base | FIN_BASE | OK（末级两管并联） |
| Q5.2 | Collector | FIN_COLL | OK |
| Q5.3 | Emitter | FIN_E2（R35 1Ω→GND） | OK |

### 2.13 Q6 BD139（SOT-32/TO-126，NPN：1=B 2=C 3=E）〈BD139_datasheet.pdf，Figure 1 NPN 引脚 (1)=B (2)=C (3)=E〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| Q6.1 | Base | Q7_GATE（R12 100 k 下拉） | OK（引脚对；驱动网见 P-15） |
| Q6.2 | Collector | MOD_SERIES（Q7 漏极，串联调幅输入端） | OK |
| Q6.3 | Emitter | +PA144（PA 供电输出，射极跟随） | OK |

### 2.14 Q8 IRF510（TO-220AB，N 沟道：1=G 2=D 3=S）〈IRF510_datasheet.pdf，TO-220AB G/D/S〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| Q8.1 | Gate | Q8_GATE（R16 10Ω ← UCC27517 OUT） | OK |
| Q8.2 | Drain | PA_DRAIN（L5/L6、C26） | OK |
| Q8.3 | Source | GND | OK（低边开关） |

### 2.15 Q1 / Q2 / Q7 AO3401A（SOT-23 P-MOS：1=G 2=S 3=D）〈AO3401A_datasheet.pdf，SOT23 Top View〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| Q1.1 | Gate | GND | OK（反接保护：栅接地常通） |
| Q1.2 | Source | FUSED_12V（输出侧） | OK（D=+12V 输入、S=输出，反接保护标准接法） |
| Q1.3 | Drain | +12V（输入侧） | OK |
| Q2.1 | Gate | GATE_KEY（R5 10k / C27） | OK |
| Q2.2 | Source | +PA35V（3.5 V 轨，输入） | OK |
| Q2.3 | Drain | PA_FEED（→ L5 → PA_DRAIN） | OK |
| Q7.1 | Gate | Q7_GATE | OK（引脚对；驱动网见 P-15） |
| Q7.2 | Source | +12V（输入） | OK |
| Q7.3 | Drain | MOD_SERIES（调制输出 → BD139 集电极） | OK |

### 2.16 Q13 S8050（SOT-23 NPN：1=B 2=E 3=C，蜂鸣器低边驱动）〈S8050_datasheet.pdf；注意该手册为 TO-92 版（E-B-C）〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| Q13.1 | Base（SOT-23 约定；手册 TO-92 为 2 脚 B） | BUZZER_B ← R34 1k ← U3.IO6 | OK（SOT-23 约定 1=B；封装与手册版本需注意，见 P-13） |
| Q13.2 | Emitter | GND | OK |
| Q13.3 | Collector | BZ_N → BZ1 负极 | OK（低边驱动，BZ1 正极接 +3V3） |

### 2.17 D4 / D5 BAT54S（SOT-23 串联双肖特基：1=A1、2=K2、3=K1/A2 公共点）〈BAT54S_datasheet.pdf，BAT54S 内部图〉

内部结构：1→D1→节点(3)，节点(3)→D2→2。即 1、3 之间为**一只正向二极管**（A1→K1），2 脚为第二只二极管的阴极。

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| D4.1 | A1（阳极） | TX_FWD（定向耦合器正向取样，R63/R64） | OK（正向检波：阳极取 TX_FWD） |
| D4.2 | K2（第二只二极管阴极） | (none) | OK（只用一只二极管，第二只悬空） |
| D4.3 | K1/A2（公共点=第一只二极管阴极） | FWD_DET → R61/C61 包络 → U8.IN+ | OK |
| D5.1 | A1（阳极） | TX_REV（反向取样，R65/R66） | OK |
| D5.2 | K2 | (none) | OK（未用） |
| D5.3 | K1/A2 | REV_DET → R62/C62 → U9.IN+ | OK |

### 2.18 D3 B5819W（SOD-123；符号 1=K、2=A）〈B5819W_datasheet.pdf："The marking bar indicates the cathode"〉

设计文档 `hardware/docs/P3-MCU-design.md`：D3 用途为「USB VBUS → +5V，反向隔离，不向 USB 口倒灌」，即**阳极接 USB1 VBUS、阴极接 +5V**。

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| D3.1 | K（阴极） | USB_VBUS_DEV（USB1 的 VBUS） | **异常 P-13（高）**：阴极接 USB 口侧，导通方向变成 +5V → USB1 |
| D3.2 | A（阳极） | +5V | **异常 P-13（高）**：应为阳极接 USB 口、阴极接 +5V |

### 2.19 D6 B340A（SMA；符号 1=K、2=A）〈B340A_datasheet.pdf，Polarity: Cathode Band〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| D6.1 | K（阴极） | PH_35（TPS54331 开关节点） | OK（续流二极管阴极接开关节点） |
| D6.2 | A（阳极） | GND | OK |

### 2.20 D1 / D7 SMBJ15A（SMB；符号 1=K、2=A）〈SMBJ15A_datasheet.pdf，单向 600 W TVS〉

| 引脚号 | 手册功能 | 原理图连接网络 | 结论 |
|---|---|---|---|
| D1.1 | K（阴极） | FUSED_12V | OK（+12 V 轨对地钳位，方向正确） |
| D1.2 | A（阳极） | GND | OK |
| D7.1 | K（阴极） | ANT_3V5（3.5 MHz 天线口） | OK（天线口 ESD/浪涌钳位，方向正确） |
| D7.2 | A（阳极） | GND | OK |

## 3. 异常清单

严重度：**严重**（会直接损坏器件或使电路完全不工作）> **高**（功能/安全失效）> **中**（性能或可靠性风险）> **低-中**/**提示**。

| 编号 | 严重度 | 器件 / 引脚 | 手册依据 | 原理图现状 | 影响与建议 |
|---|---|---|---|---|---|
| P-01 | **严重** | U10 BQ77915 pin2 AVDD、pin19 VTB | Table 7-1：AVDD“Analog supply (only connect to a capacitor)”、VTB“Thermistor bias output”；§8.1 绝对最大：VC0/SRN/SRP/TS/AVDD/CCFG/CBI 与 VTB/OCDP 均 **−0.3~3.6 V** | 两脚都直接接 `BAT_B+`（3S 满电 12.6 V） | 上电即超绝对最大，稳压器/偏置电路损坏。AVDD 应只接电容到 VSS；VTB 应接 RT2 上端（热敏分压），或不用时经 10 k 到 TS/VSS |
| P-02 | **严重** | U7 TLV9061 pin5 V+ | SBOS839N：供电范围 **1.8–5.5 V** | 接 `+12V` | 上电即损坏。`hardware/docs/P5-topology.md` 已记为 OPEN。**round5 状态：已修复**——U7 已换成 **TLV9301IDBVR**（4.5–40 V，SOT-23-5；手册 SBOS941D 已补进库），DBV 引脚逐条核对 OK；但 **BOM 仍是 TLV9061IDPWR**，需重新导出 BOM |
| P-03 | **高** | U10 pin10 SRP / pin11 SRN | Table 7-1：SRP=“battery side of the sense resistor”，SRN=“pack side” | SRP 接 `SENSE`（Q9.S/R43.1，保护 MOS 侧=PACK 侧）；SRN 接 `BAT_B-`（电池侧） | 采样极性反了：放电时 SRP−SRN 变正，芯判定为充电 → OCD1/OCD2/SCD 与充放电状态判断全部反向（放电过流可能不保护）。应对调：SRP=BAT_B-、SRN=SENSE |
| P-04 | **高** | U10 pin22 PRES | Table 7-1 / §8.5：“Drive high for NORMAL mode. Leave floating for HIBERNATE”，VPRESH=1.25–1.75 V | 接 `GND`（0 V） | 芯片被置于/停留在 HIBERNATE 模式，保护与 CHG/DSG 驱动可能不工作。应经 ≥1 MΩ（或直接）接 VDD/BAT+ 拉高（注意 PRES 绝对最大 36 V，可直连 BAT_B+） |
| P-05 | **高** | U11 IP2368 pin9 VBUSG | 引脚表：“VBUS 输入路径 NMOS 控制引脚”；第 17 页应用图：VBUSG 经 R2 100 Ω 驱动输入 NMOS Q1 栅极 | 与 pin8 VBUS 同网 `USB_VBUS`（且 BOM 无输入 NMOS） | 栅驱动输出被硬钳到 VBUS 输入（PD 最高 20 V），既无法控制，又有把驱动级置于高压的风险。应补输入 NMOS（Q1）+100 Ω 栅极电阻，VBUSG 单独成网 |
| P-06 | 中 | U11 pin10 VBUS_I、pin12 VIO、pin13 CSP1、pin14 CSN1、pin15 PCIN、pin32 VCCIO | 引脚表 + 第 17 页应用图：输入分流 R4=5 mΩ、R2 100 Ω、VIO 1 µF、VCCIO 2.2 µF | 全部 `(none)`（悬空） | ①输入电流采样链缺失 → PD 输入功率协商/输入限流/输入过流保护失效；②VIO、VCCIO 为内部 LDO 的 I/O 供电节点，缺去耦会导致数字/协议部分不稳定。建议补 5 mΩ 输入分流 + 去耦电容 |
| P-07 | 中 | U10 pin15 LPWR | Table 7-1：“For a single device, leave the LPWR pin floating” | 接 `GND` | 单器件应用应悬空（堆叠时接下一级 PRES）。当前接 GND 非手册用法，建议悬空 |
| P-08 | 低-中 | U10 pin17 OCDP | Table 7-1：经电阻到 VSS 编程 OCD1/2 延时（堆叠上层用 10 MΩ） | 直接 0 Ω 接 `GND` | 等效编程电阻 0 Ω，落在手册表格之外，OCD 延时可能取最短档或未定义，保护时序需复核；建议按需要的延时装对应阻值 |
| P-09 | **高** | U11 pin16/17/19/20/22/23/24（HG1、BST1、LG1、LG2、BST2、HG2、PCON） | 第 17 页应用图：H 桥 4 只 NMOS + 自举电容，组成同步升降压功率级 | 全部悬空，且 BOM 中没有这 4 只功率 NMOS 与自举电容 | 升降压功率级完全没有接：充电/放电回路不存在 → **无法充电**。需补 4×N-MOS（含半桥自举电容）+ 峰值采样网络（PCON） |
| P-10 | **严重** | U3 ESP32-C3-MINI-1 pad 1,2,11,14,36–53（共 22 个 GND 焊盘） | Module datasheet Table 3-1：这些焊盘均为 **GND** | round1：22 个地焊盘全部落在**孤立网 `$2N2293`**（未接任何 GND 符号） | 模组地悬空 → 芯片无地参考，整机不可能工作。**round5 状态：已修复**——22 个 GND 焊盘已并入 `GND`（`$2N2293` 网已消失），建议后续按热焊盘规则补接地过孔 |
| P-11 | **高** | U11 pin28 LX | 引脚表：“系统 5 V 供电 BUCK 输出电感连接点，**默认悬空**” | 与 pin21 LX2 / L1.2 同网 `LX_BOOST`（即升降压电感节点） | 把内部 5 V BUCK 开关节点直接短到升降压电感节点：手册要求该脚不用时悬空（用时要自己的电感+输出电容）。当前接法会干扰升降压节点甚至损坏内部功率管，应断开 |
| P-12 | 中 | U11 pin35 VSET（R50） | 第 7/17 页：`VTRGT=4000+0.02*RVSET` mV；RVSET≥20 k → **4.40 V/节**；RVSET=10 k → 4.20 V/节 | **BOM 记 R50 = 100 kΩ**（→4.40 V/节 ×3S = 13.2 V）；`hardware/docs/AUDIT.md` 却记 R50 = 10 kΩ（→12.6 V）。两处记录不一致，需以实际贴装值为准 | 若实际是 100 kΩ：单节 4.40 V 超出常规锂电 4.2 V 上限（3S 13.2 V）→ 过充风险；若为 10 kΩ 则符合意图，应同步修正 BOM。建议核对后在 BOM/AUDIT 之间统一为 10 kΩ（4.20 V/节 = 12.6 V） |
| P-13 | **高** | D3 B5819W pin1/2 | 手册：marking bar = 阴极；`P3-MCU-design.md`：USB VBUS → +5V、反向隔离、不向 USB 口倒灌 | 符号 pin1=K 接 `USB_VBUS_DEV`，pin2=A 接 `+5V`（即 +5V→USB1 导通） | 二极管方向与设计意图相反：①USB1 口不能给板供电；②板上 +5V 会经 D3 倒灌到 USB1 的 VBUS（插入主机时向主机倒灌）。应交换 pin1/pin2 网络（阳极接 USB_VBUS_DEV、阴极接 +5V） |
| P-14 | 提示 | U3 pad22 IO8（BOOT_KEY） | ESP32-C3 模组手册 §4.1：下载模式由 **GPIO9** 拉低决定（GPIO2/8/9 为 strapping） | round1：BOOT_KEY 接 IO8、IO9 被编码器 A 占用 | 复位时按此键**无法**进入下载/烧录模式（只改变 GPIO8 strapping）。**round5 状态：已修复**——已互换为 BOOT_KEY→IO9(pad23)、ENC_A→IO8(pad22)，BOOT_KEY 有 R24 10 k 上拉，复位为高，按下降至低 → 可进下载模式 |
| P-19 | 提示 | U12 pin6 A0 | MCP4725 手册：A0 可接 VDD 或 VSS，用于选择 I²C 地址（VSS=0x60，VDD=0x61） | round1：A0 接 GND（0x60）；**round5 已改为接 +3V3（0x61）** | 引脚功能本身合法（OK），但 **I²C 地址从 0x60 变为 0x61**，固件必须同步，否则 DAC 无响应（音调链路失效）。建议在 P3-MCU 设计文档/固件里明确地址 |
| P-15 | 提示 | U7 OUT → R11 → MOD_FB 与 Q7_GATE/Q6.B 的驱动网 | TLV9061 应用：OUT 应驱动被调管（BD139 基极/Q7 栅极），反馈从输出分压回 IN− | `MOD_DRV`(U7.OUT,R11) 只经 R11 回到 `MOD_FB`(U7.IN−)；而 BD139 基极/Q7 栅极网 `Q7_GATE` 只有 R12 100 k 到 GND | 调制管基极/栅极没有驱动源，串联调幅级不会工作（OUT 只驱动了自己的反馈网络）。建议把 R11 一端改接 `Q7_GATE`，反馈分压单独留在 `MOD_FB` |
| P-16 | 提示 | U5 TPS54331 反馈分压 R14/R15 | 0.8 V 基准：Vout=0.8×(1+R14/R15) | R14=100 k、R15=6.8 k → 目标 **12.56 V** | 与 `+PA35V` 的 3.5 V 意图不符（3.5 V 需 R14≈23.4 k）。按现参数输出会被 +12 V 输入限制在 ~11.5 V，3.5 MHz PA 过压。建议 R14 改 23.4 k（或 22 k+微调） |
| P-17 | 提示 | U10 pin23/24 CTRC/CTRD | §8.5 VCTR1：“Enable FET driver (VSS)”，Enabled < 0.6 V（相对 **VSS**） | 接 `GND`（系统地） | 电平方向正确（低=使能），但参考点应为 VSS(BAT_B-)。因 P-18 的 `PACK_NEG` 未接 GND，当前 GND 与 VSS 不是同一节点，需在 P-18 修复后复验 |
| P-18 | **严重** | BMS 保护 MOS 回路：Q10.S（`$7N1832`/PACK_NEG） | 拓扑要求：BAT_B- —R43— SENSE —Q9— FET_MID —Q10— PACK− → 系统 GND | `$7N1832` 只连 U10.pin14(LD) 与 Q10.S，**未接 GND** | 电池负端到整板地没有直流通路：保护 MOS 不在供电回路内，整机无法由电池供电。应把 PACK−（`$7N1832`）接入 `GND`（并与 U10.LD 保持一致） |

### 3.1 未发现异常的器件（逐脚已核对）

U1 TPS562201、U2 AMS1117、U4 Si5351A、U5 TPS54331（引脚映射无误）、U6 UCC27517、U7 TLV9301IDBVR（round5 换型后，DBV 5 脚全对）、U8/U9 TLV9061（DCK）、U12 MCP4725（pin 级全对，仅 A0 改为 +3V3 见 P-19）、Q1/Q2/Q7 AO3401A、Q3/Q4/Q5 2SC3357、Q6 BD139、Q8 IRF510、Q13 S8050、D4/D5 BAT54S、D6 B340A、D1/D7 SMBJ15A —— 其引脚号与手册 pin function 表**一致**。

### 3.2 无法用本手册判定的项（如实标注）

- **S8050（Q13）**：库内 `S8050_datasheet.pdf` 为 UTC **TO-92** 版（管脚 1=E 2=B 3=C），本板为 **SOT-23**（符号 1=B 2=E 3=C，与 JEDEC SOT-23 NPN 约定一致）。两者编号体系不同，故只核到“SOT-23 约定”；建议补一份 SOT-23 版 S8050 手册后再做编号级确认。
- **B5819W/B340A/SMBJ15A（D3/D6/D1/D7）**：三份手册都只给**极性**（阴极色带），不给 1/2 引脚编号。本报告按原理图符号（1=K、2=A）核对极性方向；封装焊盘 1/2 与丝印阴极带是否一致需在 PCB 阶段确认。
- **U11 IP2368 pin2 LT**：手册仅注“照明解码脚”，本版未给悬空时的默认行为说明，按“不用照明即悬空”处理。
- **EC1106S（编码器）、有源蜂鸣器、0.96" OLED 模组**：无厂商手册入库；本次按符号引脚名（A/B/C/D/E/EP、+/-、GND/VCC/SCL/SDA）与原理图连接核对：ENC1 = A→ENC_A、B→ENC_B、C→GND、D→ENC_SW、E→GND、EP×2→GND；BZ1 +→+3V3、−→Q13.C；OLED1 = GND/VCC(+3V3)/SCL/SDA ✓。

## 4. 方法与可复现步骤

1. **手册库**：`assets/datasheet/_manifest.json` 逐条复算 `sha256` 前 16 位、`bytes`、`pages`；新增 8 份先落到 `assets/datasheet/`，校验通过后再写清单（未删除/覆盖既有 13 条）。
2. **网表**：`json.load(open('hardware/docs/_work/_nets_round1.json', encoding='utf-8-sig'))`，把 `pins` 里的 `REF.PIN` 反向索引成 `器件 → {引脚: 网}`。
3. **符号引脚名**：解析 `hardware/eda/ARDF-Beacon-HW/sch/Schematic1/P*_*.esch2` 中 `docType=SYMBOL` 文档的 `PIN`/`ATTR(Pin Name, Pin Number)`（只读）。用于把 `1/2/3` 映射成 `G/D/S`、`B/C/E`、`K/A`、`SRP/SRN` 等，避免仅凭编号误判。
4. **手册引脚表**：PyMuPDF 抽取每份 PDF 的 Pin Configuration/Functions 页；对图形化的内部结构（BAT54S 串联接法、BD139 引脚 (1)(2)(3)）用 600 dpi 裁剪图人工确认。

复现命令（PowerShell，仓库根目录）：

```powershell
$py = "C:\Users\Admin\.dsh\dsh-runtimes\dsh-next-primary-runtime\dependencies\python\python.exe"
& $py -c "import fitz, hashlib, json; ..."   # 见本次会话临时脚本（已在报告中给出等价步骤）
```

## 5. 与最新网表（round5，01:12）的差异 —— 已修复 / 仍待处理

本报告逐脚核对的**基线是任务指定的 `hardware/docs/_work/_nets_round1.json`**；核对期间其他协作者在持续改图（`_nets_round2…round5.json`，最后一份 01:12:48 落盘）。以下用 round5 与 round1 的差异，说明哪些结论已经“过期”、哪些仍然成立。

| 项目 | round1（本报告基线） | round5（最新） | 结论 |
|---|---|---|---|
| U3 的 22 个 GND 焊盘 | 孤立网 `$2N2293` | 全部并入 `GND`，`$2N2293` 消失 | **P-10 已修复** |
| U7（调制运放） | TLV9061IDPWR，pin2=MOD_FB / pin3=GND / pin4=TONE_1K / pin5=+12V（超压） | 换为 **TLV9301IDBVR**（SOT-23-5），pin2=GND / pin3=TONE_1K / pin4=MOD_FB / pin5=+12V | **P-02 已修复**；已补 TLV9301 手册并按 DBV 引脚表核对：1=OUT ✓、2=V− ✓、3=IN+ ✓、4=IN− ✓、5=V+ ✓（4.5–40 V，+12 V 安全） |
| U3 pad22/pad23 | BOOT_KEY / ENC_A | ENC_A / BOOT_KEY（已互换） | **P-14 已修复**（BOOT_KEY 现在 GPIO9，可进下载模式） |
| U12.A0（MCP4725 pin6） | GND → I²C 地址 0x60 | **+3V3 → 地址 0x61** | 新增 **P-19 提示**：引脚合法，但固件地址必须同步 |
| U10 pin2 AVDD、pin19 VTB | BAT_B+（12.6 V） | 未变 | **P-01 仍存在（严重）** |
| U10 pin10 SRP / pin11 SRN | SENSE / BAT_B-（反） | 未变 | **P-03 仍存在** |
| U10 pin22 PRES、pin15 LPWR、pin17 OCDP | GND | 未变 | **P-04 / P-07 / P-08 仍存在** |
| U11 pin9 VBUSG、pin28 LX | USB_VBUS / LX_BOOST | 未变 | **P-05 / P-11 仍存在** |
| U11 pin10/12/13/14/15/32 与 H 桥 16/17/19/20/22/23/24 | 悬空 | 未变 | **P-06 / P-09 仍存在** |
| U11 pin35 VSET（R50） | 100 kΩ（BOM） | 未变 | **P-12 仍存在**（需与 AUDIT 的 10 kΩ 对齐） |
| D3 B5819W | K=USB_VBUS_DEV、A=+5V | 未变 | **P-13 仍存在** |
| 调制驱动（`MOD_DRV`/`MOD_FB`/`Q7_GATE`） | U7.OUT 仅经 R11 回自己的 IN−；Q6.B/Q7.G 只有 R12 100 k 下拉 | 未变（`reroute_modfb.js` 只改了 U7 pin4） | **P-15 仍存在** |
| `$7N1832`（PACK_NEG，Q10.S / U10.LD） | 未接 GND | 未变 | **P-18 仍存在（严重）** |
| U5 反馈分压 R14/R15 | 100 k / 6.8 k | 未变 | **P-16 仍存在**（参数需人工确认） |

**汇总**：round5 已解决 3 条（P-02、P-10、P-14），新增 1 条提示（P-19）；**仍待处理 16 条 = 2 严重（P-01、P-18）+ 6 高（P-03、P-04、P-05、P-09、P-11、P-13）+ 3 中（P-06、P-07、P-12）+ 1 低-中（P-08）+ 4 提示（P-15、P-16、P-17、P-19）**。

> 说明：本报告只做核对，不改图。上表“仍存在”的判定基于 round5 网表；若后续轮次继续修正，以最新网表复核为准。建议修复顺序：P-01/P-18（会损坏器件/整机不工作）→ P-03/P-04（保护失效）→ P-09/P-05/P-11（充电链路）→ P-13（倒灌）→ 其余。

受影响的其他文档（供后续修复参考，本次均未修改）：`hardware/docs/AUDIT.md`（R50 记 10 kΩ 与本板 BOM 100 kΩ 不一致）、`hardware/docs/P5-topology.md`（TLV9061 供电 OPEN 项，round5 已换型）、`hardware/bom/ARDF-Beacon-HW_BOM.csv`（U7 仍写 TLV9061IDPWR；缺 H 桥 4×NMOS、输入 NMOS Q1、输入分流 R4）。
