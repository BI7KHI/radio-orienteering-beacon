# hardware/ — 硬件工作目录

ARDF 信标发射机（3.5 MHz / 144 MHz 双频）的硬件设计与嘉立创EDA 专业版工程。

```
hardware/
├── eda/ARDF-Beacon-HW/          ← EDA 工程（.eprj3 文件夹格式，可进 Git）
│   ├── ARDF-Beacon-HW.eprj3
│   ├── sch/Schematic1/          ← 6 页原理图
│   │   ├── P1_Power.esch2        电源与保护
│   │   ├── P2_MCU.esch2          主控 / 人机 / 采样
│   │   ├── P3_Synth.esch2        频综与时钟
│   │   ├── P4_PA_3V5.esch2       3.5 MHz 功放链
│   │   ├── P5_PA_144.esch2       144 MHz 功放链
│   │   └── P6_Antenna.esch2      天线端口 / VSWR 检测
│   ├── pcb/PCB1.epcb2
│   └── panel/Panel1.epan2
├── tools/                       ← 视觉回环与审核流水线
│   ├── render.ps1                渲染指定页 → PNG（视觉回环）
│   ├── audit.ps1                 一键审核：ERC + 封装 + 料号
│   ├── audit.js                  ERC / 网表 采集
│   ├── gen_props_dump.py         生成器件属性 dump 脚本
│   ├── build_audit.py            生成 AUDIT.md
│   └── netcheck*.js              网表连通性核查
├── docs/
│   ├── AUDIT.md                  审核报告（器件/封装/料号/连通性）
│   ├── SCHEMATIC-STYLE.md        绘图规范 + 可读性 R1–R9 + 视觉回环
│   └── P*-render.png             各页渲染图
├── bom/                         ← 导出 BOM / 坐标（待生成）
└── mech/                        ← 结构件（拉杆天线接口、外壳）
```

## 设计依据

- 方案与选型：[`../assets/documents/Hardware-Solution.md`](../assets/documents/Hardware-Solution.md)
- 器件手册：[`../assets/datasheet/`](../assets/datasheet/)（13 份 + `_manifest.json`）
- 计算书：[`../tools/rfcalc.py`](../tools/rfcalc.py)

## 打开工程

```powershell
$exe = 'C:\Program Files (x86)\lceda-pro\lceda-pro.exe'
& $exe open --path "C:/Users/Admin/Desktop/radio-orienteering-beacon/hardware/eda/ARDF-Beacon-HW/ARDF-Beacon-HW.eprj3"
```

## 视觉回环（画完必须看图）

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File hardware\tools\render.ps1 -Page P4_PA_3V5
# → hardware\docs\P4_PA_3V5-render.png，然后逐项对照 SCHEMATIC-STYLE.md 的 R1–R9 打分
```

## 审核（交付前必须全绿）

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File hardware\tools\audit.ps1
# → ERC 汇总 + hardware\docs\AUDIT.md（每页器件/封装/LCSC 表 + 问题清单 + 连通性）
```

当前审核结论（见 `docs/AUDIT.md`）：

| 项 | 状态 |
|---|---|
| 工程结构 / 6 页图页命名 | ✅ |
| 图页尺寸 A4、标题栏自动字段 | ✅（明细表 API 在本工程不可用，见下） |
| `format validate` | ✅ 6 页 0 error |
| ERC（`sch_Drc.check`） | ✅ 0 error（152 条 warning：悬浮/悬空/flag-to-net，见 AUDIT） |
| 器件标准化（真实 LCSC + 封装） | ✅ 133 件全绑定，0 缺失 |
| 电源网络连通 | ✅ GND 99 脚、+3V3 21 脚、+12V 11、+5V 5、+PA35V 6、+PA144 5 |
| 信号网络连通 | ✅ ≥2 脚网络 78 / 单脚 17（修复前 55 / 127） |

## 已知未闭合项（下一轮）

1. **网络名显示**：同名分组是连通的必要条件，画布会显示网络名。交付看图可关掉
   「设置 → 原理图 → 显示网络名称」，网表数据不受影响；不要为了好看删名字，那会断网。
2. **剩余 43 个无网络引脚**：多为刻意 NC（ESP32 未用 IO、BAT54S 备用管脚、USB ID、SW 备用脚），
   少量待接（USB D+/D− 到 GPIO18/19、U7 反馈网络）需下一轮补齐。
3. **图页明细表**：`modifySchematicPageTitleBlock` 在本工程返回 `DOCUMENT_NOT_READY`
   （页面模板无明细表定义），绘制/审阅/版本信息改由每页说明块首行承载。
4. **P5 TLV9061 供电矛盾**：5.5 V max 却接 +12 V（agent 已在说明块标注），量产需换 36 V 运放或加 PNP 移位。
5. **BOM 导出**：审核通过后用 `sch_ManufactureData` 导出并核对与 `AUDIT.md` 一致。

## 网表驱动的布线流程（P1/P2/P3/P4/P6 已按此完成）

每页的**设计意图**先写成显式网表，再由脚本生成布线，避免"边画边猜"：

```
hardware/docs/netlist-P1.json     9 条网络
hardware/docs/netlist-P2.json    12 条网络
hardware/docs/netlist-P3.json    10 条网络
hardware/docs/netlist-P4.json    21 条网络
hardware/docs/netlist-P6.json     8 条网络

& ...\python.exe hardware\tools\gen_clean_rebuild.py hardware\docs\netlist-P4.json
lceda-pro invoke --session <id> --code-file lceda-harness\probes\clean_P4_PA_3V5.js
```

`gen_clean_rebuild.py` 依次执行：**解全器件 No-Connect → 删该页全部导线组 → 按网表铺命名短桩 → 复标 NC**。

### 当前验收

| 项 | 值 |
|---|---|
| ERC | 0 error / 8 warning |
| SHOWFLOATING / SHOWDANDLING | 0 / 0 |
| 多点网络 | 62 |
| 六页 format validate | 全部 0 error |
| 已按网表重建 | P1 / P2 / P3 / P4 / P6 |
| 未完成 | **P5**（144 MHz 功放的偏置网络尚未写成网表） |

## 电源方案升级：3S 18650 + BMS + PD 充电（P7_BMS）

电源从"单节锂电 + DC 座"升级为**三节 18650 串联（3S，9.0–12.6 V）**，新增图页
`P7_BMS`，选型见 `docs/BMS-SELECTION.md`。

| 环节 | 器件 | LCSC | 说明 |
|---|---|---|---|
| 保护 + 均衡 | BQ7791500PWR | C2876946 | 3S 过充/过放/过流/短路/过温 |
| PD 受电 | CH224K | C970725 | 请求 20 V |
| 充电 | CN3767 | C81968 | 3S CC/CV 1.5 A → 12.6 V |
| 电源开关 | AO3407 + SS-12D00 | C727158 / C22355741 | 高边 P-MOS + 机械开关 + 软启动 RC |
| 电池接口 | XH2.54-4P | C2932680 | B− / B1 / B2 / B+ |
| 输出 | HDR 1x2P | C124375 | → `+12V`（与 P1 同名合并） |

图页内含 27 个器件、19 条网络，已布线并通过校验。

**待确认**：
1. BQ77915 阈值是出厂定制项，采购前需核对 C2876946 的具体阈值版本。
2. 当前 R40–R42 为"常接泄放式"均衡电阻（直接跨电芯）；量产应改为由 BQ77915 的
   CBO/CBI 控制外部均衡管，或选用带内置均衡开关的变体，避免持续泄放。
3. CN3767 输入耐压需按数据手册复核（PD 20 V 输入下 ≥26 V 余量）。
