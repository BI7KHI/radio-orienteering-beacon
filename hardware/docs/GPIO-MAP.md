# ESP32-C3-MINI-1-N4X 引脚/GPIO 核对表（GPIO MAP）

> 依据：`assets/datasheet/ESP32-C3-MINI-1_datasheet.pdf`（v2.2）Table 3-1 引脚定义 / §4 Boot Configurations；`ESP32-C3_series_datasheet.pdf`（v2.5）。
> 数据来源：`hardware/docs/_work/_nets_round7.json`（修复后网表）+ `sch_SourcePin.getGeometry`（逐页实测坐标）。
> 结论级别：✔ 与手册一致；⚠ 有约束/风险；✘ 不一致（已在本轮修复的用「已修」标注）。

## 1. 53 焊盘 → 网络（实测）

| 焊盘 | 符号名 | 手册功能 | 原理图网络 | 结论 |
|---|---|---|---|---|
| 1, 2, 11, 14, 36–53 | GND | Ground（22 脚） | `GND` | ✔（本轮修复：原为孤立网 `$2N2293`） |
| 3 | 3V3 | 电源 | `+3V3` | ✔ |
| 4, 7, 9, 10, 15, 17, 24, 25, 28, 29, 32–35 | NC | NC（14 脚） | 已标 No-Connect | ✔ |
| 5 | IO2 | GPIO2 / ADC1_CH2 / FSPIQ | `ADC_VSWR_REV` | ⚠ strapping 脚（见 §2），ADC 采样合理 |
| 6 | IO3 | GPIO3 / ADC1_CH3 | `NTC_SENSE` | ✔（本轮修复：原来悬空） |
| 8 | EN | 高有效使能（禁止悬空） | `+3V3` | ✔ 合法；建议加 10 kΩ + 1 µF RC（见 §3） |
| 12 | IO0 | GPIO0 / ADC1_CH0 / XTAL_32K_P | `VBATT_SENSE` | ✔ ADC1_CH0 |
| 13 | IO1 | GPIO1 / ADC1_CH1 / XTAL_32K_N | `ADC_VSWR_FWD` | ✔ ADC1_CH1 |
| 16 | IO10 | GPIO10 / FSPICS0 | `ENC_SW` | ✔ |
| 18 | IO4 | GPIO4 / ADC1_CH4 / FSPIHD / MTMS | `I2C_SDA` | ✔（JTAG 脚，烧录用 USB-Serial-JTAG 不冲突） |
| 19 | IO5 | GPIO5 / ADC2_CH0 / FSPIWP / MTDI | `I2C_SCL` | ✔ |
| 20 | IO6 | GPIO6 / FSPICLK / MTCK | `BUZZ_DRV` | ✔ |
| 21 | IO7 | GPIO7 / FSPID / MTDO | `ENC_B` | ✔ |
| 22 | IO8 | GPIO8 / strapping（"Any value" 允许 SPI boot） | `ENC_A` | ⚠ 非 BOOT 关键脚（本轮由 IO9 换入） |
| 23 | IO9 | GPIO9 / strapping（**SPI boot 必须为 1**） | `BOOT_KEY` | ✔ 与 Espressif 参考设计一致（10 kΩ 上拉 + 按键到 GND） |
| 26 | IO18 | GPIO18 / USB D− | `USB_DM` | ✔ 固定 USB 功能 |
| 27 | IO19 | GPIO19 / USB D+ | `USB_DP` | ✔ |
| 30 | RXD0 | GPIO20 / U0RXD | `USER_KEY` | ✔ 复用为普通 GPIO |
| 31 | TXD0 | GPIO21 / U0TXD | `PWM_35` | ✔ 复用为 LEDC PWM → TPS54331 FB 功率控制（V2.1；MCP4725/TONE_1K 已删除） |

## 2. Strapping / 启动约束（手册 §4）

| Strapping | 默认 | SPI Boot 要求 | 本机网络 | 结论 |
|---|---|---|---|---|
| GPIO2（焊盘 5） | Floating | 推荐上拉到 1（"due to glitches"） | `ADC_VSWR_REV`（U9 运放输出，无 RF 时约 0 V） | ⚠ 复位瞬间为 0；手册注①说明 GPIO2 不决定 boot 模式，仅建议上拉；可接受，Layout 时该网络远离干扰源 |
| GPIO8（焊盘 22） | Floating | 任意值 | `ENC_A`（10 kΩ 上拉 + 编码器触点） | ✔ 任意值允许 SPI boot；低电平仅关闭 ROM 打印 |
| GPIO9（焊盘 23） | 弱上拉 1 | **必须为 1** | `BOOT_KEY`（10 kΩ 上拉 + 按键到 GND） | ✔ 按键=下载模式，松开=正常启动 |

> 本轮修复前 `ENC_A` 在 GPIO9：EC11 在非定位点可能把 GPIO9 拉低 → 上电进入 Joint Download Boot（不启动）。已交换到 GPIO8，消除该风险。

## 3. 仍需注意的三项

1. ~~TONE_1K 双驱动~~（V2.1 已解决）：MCP4725 与 TONE_1K 随 144 MHz 链路删除，GPIO21 改作 `PWM_35`（功率控制）。历史记录：
   - 启动时 ROM 会从 U0TXD 打印（约几十 ms），此时 PA 尚未使能，无射频风险；
   - 但固件必须把 GPIO21 配置为**输入/高阻**，否则 UART 输出会与 DAC 抢线并使调制失真。
   - 建议（Layout 前决定）：在 U3.31 与 TONE_1K 之间串 10 kΩ，或直接去掉该连接（DAC 已是主音源）。
2. **EN 直接接 +3V3**：手册只要求"不得悬空"，直接接合法；但无上电复位延时。建议加 10 kΩ 上拉 + 1 µF 到地（Espressif 硬件设计指南推荐），可提高上电可靠性。
3. **ADC 量程**：VBATT_SENSE 12.6 V → 2.91 V（R21 100 k/ R22 30 k），ABT 11 dB 档上限 ≈3.1 V，余量 6%；NTC 0–45 °C → 1.09–2.41 V；VSWR 缓冲器满摆幅可到 3.3 V，极端驻波时略超 ADC 推荐量程（绝对最大 3.6 V 内，不损坏），固件可按 3.1 V 饱和处理。

## 4. 固件应使用的地址/引脚汇总

| 项目 | 值 |
|---|---|
| 电池电压 | IO0 / ADC1_CH0，`Vbat(mV) = ADC × 3.278` |
| 正向/反向驻波 | IO1 / ADC1_CH1、IO2 / ADC1_CH2 |
| NTC | IO3 / ADC1_CH3 |
| I²C | SDA=IO4、SCL=IO5；**Si5351A=0x60、MCP4725=0x61（A0=1）**、OLED=0x3C |
| 蜂鸣器 | IO6 |
| 编码器 | A=IO8、B=IO7、按键=IO10 |
| BOOT / USER 键 | IO9 / IO20(RXD0) |
| USB | D−=IO18、D+=IO19 |
| 功率控制 | GPIO21(PWM_35) 输出 20 kHz PWM，经 RC 滤波后注入 TPS54331 FB |
