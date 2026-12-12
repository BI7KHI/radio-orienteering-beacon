# ANSYS HFSS 天线仿真验证报告（ARDF 信标）

> **v1.0 适用性（2026-12-13）**：`whip35.aedt`（3.5 MHz 加感鞭）仍为现行模型；
> `dip144.aedt`（144 MHz 半波偶极）为历史模型，对应发射链路已删除。

> **注意（V2.0，2026-12-12）**：144 MHz 发射机已删除，`dip144.aedt` 为历史模型，不再用于本设计；现行仿真对象仅 `whip35.aedt`（3.5 MHz 加感鞭）。

> 版本：V1.0　日期：2026-12-11
> 工具：Ansys Electronics Desktop 2025 R2（`D:\Program Files\ANSYS Inc\v252\AnsysEM\ansysedt.exe`），
> 批处理脚本：`ansysedt.exe -ng -runscriptandexit <script.py>`，脚本引擎 IronPython 2.7.4
> 工程文件：`hardware/ansys/whip35.aedt`（3.5 MHz 加感鞭状天线）、`hardware/ansys/dip144.aedt`（144 MHz 半波偶极）
> 对应原理图：P6_Antenna / P5_PA_3V5 / P6_PA_144；设计依据：`hardware/docs/RF-System.md`、`assets/documents/Hardware-Solution.md` §6.1/§6.2

---

## 0. 摘要（先看这一段）

| 项目 | 状态 | 说明 |
|---|---|---|
| HFSS 授权与批处理 | ✅ 已打通 | 需自行启动 PLE 授权服务并把 license 端口从 1055 改到 10555（见 §1） |
| 3.5 MHz 鞭状天线几何/材料/边界/网格/求解 | ✅ 建模并求解完成 | 295,445 四面体，2 个自适应步收敛，矩阵 1.83 M 未知量，单次完整求解 ~30 min |
| 3.5 MHz 端口（lumped port）阻抗 | ❌ 不可信 | 端口面未与导体"键合"，实测呈 ~0.09 pF 串联电容（详见 §5） |
| 144 MHz 偶极几何/边界/求解（3 频点） | ✅ 求解完成 | 144.5 / 144.7 / 144.9 MHz 三个离散频点全部收敛 |
| 144 MHz 端口阻抗 | ❌ 不可信 | 同一端口问题，实测呈 ~3 fF 间隙电容 |
| 辐射效率 / 峰值增益 | ❌ 未取得 | 远场需在端口有效后才能算，本次未产生有效远场数据 |
| 独立解析/工程数值校核 | ✅ 完成 | 加感量、Zin、VSWR、偶极谐振长度（§6），与设计文档一致 |

**结论先说**：**原理图的馈电假设在"设计计算"层面是自洽的**（50 Ω 功放 → 1:4 un-un → 8 m 加感鞭；50 Ω → 半波偶极），
但**本次 HFSS 未能给出可信的端口阻抗/效率/增益**，原因是 AEDT 2025 R2 的 COM/批处理 API 无法正确建立
"lumped port 面 ↔ 导体"的键合（GUI 里点选可以，脚本路径失败）。**因此"仿真已验证天线馈电"这句话不能给**；
需要按 §7 的修复路径重跑（GUI 手工建端口，或改用同轴波端口）。所有失败的调用与原始报错都在 §5 逐条列出，可复现。

---

## 1. 环境与授权（本次踩到的坑，必须记录）

首次运行 HFSS 设计创建即失败：

```
[error] Cannot connect to license server system.
Feature hfss_gui, Server name 127.0.0.1, License path 1055@localhost;
FlexNet Licensing error -15,10. System Error 10061 "WinSock Connection refused"
```

根因有两条，都不是"没装授权"：

1. **授权服务没启动**。机器上装了 `Ansys PLE Licensing 2025 R2`（`D:\Program Files\Ansys PLE Licensing 2025 R2\`，
   内含 `license_files\ansyslmd.lic`、`winx64\lmgrd.exe`、`winx64\ansyslmd.exe`），但服务
   `Ansys PLE Licensing 2025 R1` 处于 Stopped，且服务 ImagePath 未带 `-c` 参数，`Start-Service` 启动后立即退出。
2. **端口 1055 落在 Windows 保留端口区间内**（`netsh int ipv4 show excludedportrange protocol=tcp` 显示
   `1024–1123` 等被 Hyper-V/WinNAT 预留），所以即便手工 `lmgrd -c ansyslmd.lic` 也报
   `Failed to open the TCP port number in the license`。

**本次采用的解法**（不修改系统授权配置，只在本会话生效）：

```powershell
# 1) 复制授权文件并把 SERVER 行的端口 1055 改为 10555
#    SERVER localhost 107C61B9B867 1055  ->  ... 10555
#    文件落在 hardware/ansys/ansyslmd_local.lic
# 2) 从 winx64 目录启动（同目录才能找到 ansyslmd 厂商守护进程）
Start-Process "D:\Program Files\Ansys PLE Licensing 2025 R2\winx64\lmgrd.exe" `
  -ArgumentList '-c','"C:\...\hardware\ansys\ansyslmd_local.lic"','-l','"C:\...\hardware\ansys\lmgrd.log"','-z' `
  -WorkingDirectory "D:\Program Files\Ansys PLE Licensing 2025 R2\winx64"
# 3) 启动 EDT 时按进程覆盖授权地址（机器级 ANSYSLMD_LICENSE_FILE 仍是 1055@localhost）
$env:ANSYSLMD_LICENSE_FILE = "10555@localhost"
& "D:\Program Files\ANSYS Inc\v252\AnsysEM\ansysedt.exe" -ng -runscriptandexit <script.py>
```

验证：`lmutil lmstat -c 10555@localhost` 显示 `license server UP`，`hfss_gui` 有 500 个可用席位；
随后 `InsertDesign("HFSS", ...)`、建模、求解全部通过。**如果后续要自动化重跑，必须先执行上面的 1)+2)（或永久修好服务配置）。**

---

## 2. 模型 A：3.5 MHz 底部加感鞭状天线（`whip35.aedt`）

### 2.1 几何（全部尺寸以米为单位建模）

| 部件 | 几何 | 材料 | 说明 |
|---|---|---|---|
| 地平面 `Ground` | 圆片，半径 20 m，z=0 | PEC（并显式加 Perfect E 边界） | 有限大 PEC 地面 |
| 下段鞭体 `WhipLower` | 圆柱 r=2 mm，z=0.30 → 1.28 m | PEC | 线圈以下 |
| 上段鞭体 `WhipUpper` | 圆柱 r=2 mm，z=1.32 → 8.30 m | PEC | 线圈以上，总长 8.00 m |
| 馈电片 `FeedSheet` | 矩形 x=-2…+2 mm，y=0，z=0…0.30 m | vacuum 片 | 底边贴地平面、顶边贴鞭体下端 |
| 加感片 `CoilSheet` | 矩形 x=-2…+2 mm，y=0，z=1.28…1.32 m | vacuum 片 | 串联加载元件（见 2.3） |
| 空气盒 `AirBox` | 50 × 50 × 27 m（x,y=-25…25，z=-2…25） | vacuum | 六面辐射边界 |

几何自检（脚本内用 `GetModelBoundingBox` 验证）：`[-20, -20, 0, 20, 20, 8.3]` ——
地面半径 20 m、鞭顶 8.30 m 均正确（这一项检查很关键：AEDT 的 `CreateCylinder` 里 `ZCenter` 是**底面圆心**，
不是几何中心；第一次建模按"中心"理解导致整根鞭子悬空 +1.5 m，端口自然不接触，已修正）。

### 2.2 边界与激励

- `Rad1`：AirBox 六个面赋 Radiation（`AssignRadiation`，`Objects:=", ["AirBox"]`）。
- `GroundPEC`：地平面显式赋 Perfect E（`AssignPerfectE`）。**这一步是必须的**：只给 2D 片赋 PEC 材料时，
  端口细化（port refinement）认不出导体，会报
  `Too few conductors were found on port Port1`；显式 Perfect E 后才通过。
- 端口：`AutoIdentifyPorts` 在 `FeedSheet` 上建 Lumped Port，参考导体 = `Ground`。
- 求解类型：**Driven Terminal**（原因见 §5：Driven Modal 的 lumped port 必须有 integration line，
  而该版本 COM API 的 `IntLine` 属性在 7 种写法下全部被拒，只能退到 Driven Terminal；
  对单端口天线两者物理等价，S/Z 参数可直接互换）。

### 2.3 加感线圈的处理（等价模型，重要说明）

任务书要求"在 z=1.30 m 处插入 series lumped RLC 片（L、R≈1 Ω、C=0）"。
本次 **`AssignLumpedRLC` 在本机版本上无法通过 COM 调用**（报错见 §5.3），因此采用**等效串联阻抗片**：

- `CoilSheet` 赋 **Impedance 边界**（`AssignImpedance`，`IsInternal:=True`），
- 该片尺寸 0.04 m（沿电流方向）× 0.004 m（横向），按"每方阻抗"换算：
  `Z_sheet = (R_coil + jωL)/ (0.04/0.004) = (R_coil + jωL)/10`，
  即 `Rsh = Rcoil/10`、`Xcoil = 2π·3.55e6·Lcoil/10`（设计变量）。
- 在 3.55 MHz 处，被积分的 40 mm 长度带来的电长度仅 0.0016λ，等效为集中串联元件是合理的。
- **代价**：`Z_sheet` 的频率依赖被固定在 3.55 MHz（3.51–3.60 MHz 内引入的 X 误差约 ±1.3%，可忽略）。

### 2.4 网格与求解设置

| 项 | 设置 |
|---|---|
| 网格操作 1 | `WhipLower`/`WhipUpper`：Length Based，Max Length = 1 m（任务书要求的"粗但有效"） |
| 网格操作 2 | `FeedSheet`/`CoilSheet`：Max Length = 1 mm（4 mm 宽的端口片必须细分到毫米级，否则端口细化失败） |
| 自适应 | MaximumPasses = 2，MaxDeltaS = 0.02，PercentRefinement = 30，Lambda Refinement 开 |
| 求解频率 | 3.55 MHz（Single） |
| 扫频 | Discrete，3.51 → 3.60 MHz，10 点（10 kHz 步进），覆盖规则频段 |

**实际求解数据**（从 `whip35.aedtresults\...\*.profile` 读出，可复现）：

| 指标 | 数值 |
|---|---|
| 初始网格 | 2,297 四面体 → 手工细化后 **228,150** → 自适应第 2 步 **295,445** 四面体 |
| 收敛 | `Adaptive Passes converged`（2 步即满足 ΔS） |
| 最大矩阵 | 1,834,777 未知量，矩阵带宽 25.6 |
| 10 个频点全部求解 | 是（`Normal Completion`） |
| 总耗时 | 1,785 s（约 30 min，含 2 次自适应 + 10 频点离散求解） |
| 峰值内存 | ~13.5 GB |

### 2.5 结果（HFSS 数字 + 为什么不能直接用）

扫频得到的端口阻抗（`Zt(FeedSheet_T1,...)`）与 VSWR（`VSWRt`，参考 50 Ω），L = 20 µH 时：

| f (MHz) | Re(Zin) Ω | Im(Zin) Ω | VSWR(50 Ω) |
|---|---|---|---|
| 3.51 | 3.246 | −509,570 | 200000（上限截断） |
| 3.55 | 3.280 | −506,477 | 200000 |
| 3.60 | 3.141 | −488,759 | 200000 |

端口自身参考阻抗 `Zot` = 50 + j0 Ω，`St` 实部 ≈ 1.000、虚部 ≈ −2×10⁻⁴，
与上述 Zin 自洽（即 **|S11| ≈ 1，全反射**）。

**这不是天线的阻抗**。判断依据：

1. Im(Zin) ≈ −5×10⁵ Ω 对应串联电容仅 **0.089 pF**——一根 8 m 鞭对地电容应是 ~60 pF（见 §6.1），差 3 个数量级；
2. 把端口片沿电流方向（z）看作一段间隙电容：X ∝ 1/C ∝ 间隙长度，实测 3.51→3.60 MHz 的 X 幅值随 f 单调减小、
   符合"纯电容"特征；
3. 在 144 MHz 偶极上做同样诊断，X 随端口间隙从 2 mm→5 mm 反向变化（−322.7 kΩ → −329.9 kΩ），
   确实是"端口片两个接触边之间的真空电容"，说明**端口片的边没有和导体电连通**。

即：几何、边界、网格、求解器都正常工作，**唯独 lumped port 的两个"端子"只连到了端口片自身，没有连到地平面/鞭体上**。
因此 Re(Zin) 只是端口细化残留的数值量，**不可作为设计依据**；效率/增益也因此未计算（没有有效入射功率）。

> 说明：本节数据是"求解确实跑完"的证据，不是"天线阻抗"的结论。§5 记录了为修复端口所做过的全部尝试。

---

## 3. 模型 B：144 MHz 半波偶极（`dip144.aedt`）

### 3.1 几何

| 部件 | 几何 | 材料 |
|---|---|---|
| 左臂 `Arm1` | 圆柱 r=2 mm，x=−0.495 → −0.0025 m（长 0.4925） | PEC |
| 右臂 `Arm2` | 圆柱 r=2 mm，x=+0.0025 → +0.495 m（长 0.4925） | PEC |
| 端口片 `PortSheet` | 矩形 x=−2.5…+2.5 mm（5 mm 间隙）、z=−2…+2 mm，y=0 | vacuum |
| 空气盒 `AirBox` | 1.4 × 0.9 × 0.9 m（x=±0.7，y,z=±0.45） | vacuum，六面 Radiation |

总长 0.99 m（= 2×0.4925 + 0.005 中心间隙），半径 2 mm（l/a = 495）。
后续尝试过 0.95/0.97/0.98/1.00 m 的长度扫描（见 §6.2 的解析结论）。

### 3.2 求解设置与实跑数据

| 项 | 设置/结果 |
|---|---|
| 网格 | 臂 Max Length 20 mm；端口片 1 mm |
| 自适应 | MaximumPasses = 4，MaxDeltaS = 0.02 |
| 求解频率 | 144.7 MHz（Single）+ Discrete 扫频 144.5 / 144.7 / 144.9 MHz |
| 结果 | 3 个频点全部求解完成（单次全程 < 2 min） |

### 3.3 结果（同样是端口问题，不可用）

| f (MHz) | Re(Zin) Ω | Im(Zin) Ω | VSWR(50 Ω) |
|---|---|---|---|
| 144.5 | 12.69 | −339,063 | 200000 |
| 144.7 | 12.69 | −338,594 | 200000 |
| 144.9 | 12.69 | −338,120 | 200000 |

Im ≈ −339 kΩ 对应 **3.2 fF**，同样只是 5 mm×4 mm 端口片的间隙电容。
正常 0.99 m 半波偶极在 144.7 MHz 应给出 **~70 + j0 Ω、VSWR ≈ 1.4、S11 ≈ −15 dB**（§6.2）；
5 个端口方案变体（参考导体 Arm1/Arm2/无、端口片宽 100%/90%、间隙 5 mm/2 mm）结果完全一致，
进一步证明是端口-导体键合的系统性问题，而非某个参数选错。

---

## 4. 报告输出文件清单

| 文件 | 内容 |
|---|---|
| `hardware/ansys/whip35.aedt` (+ `.aedtresults`) | 8 m 加感鞭模型（含网格/解） |
| `hardware/ansys/dip144.aedt` (+ `.aedtresults`) | 0.99 m 偶极模型（3 频点解） |
| `hardware/ansys/whip35_dt.log` / `dip144.log` | EDT 批处理日志（含全部警告/错误原文） |
| `hardware/ansys/wZt.txt` / `wS.txt` / `wVswr.txt` | 鞭天线 Zin / S11 / VSWR 原始数据（JSON 文本） |
| `hardware/ansys/dip144_S11.txt` / `dip144_Gain.txt` | 偶极报告数据（Gain 为空报告，见 §5） |
| `hardware/ansys/analytic_check.py` | 解析校核脚本（感应电动势法 + 传输线模型） |
| `hardware/ansys/ansyslmd_local.lic` | 改到 10555 端口的授权文件副本 |
| `hardware/ansys/lmgrd.log` | 授权服务日志 |
| 截图 | **无**。全程 `-ng`（无图形）批处理运行，没有可用截图；数据以 JSON/CSV 文本形式落盘 |

---

## 5. 端口问题的完整排查记录（可复现）

目标：在 Driven Modal 下用 `AssignLumpedPort`（带 integration line）或 `AssignLumpedRLC`（带 current line）。
该版本 AEDT 的 COM 属性表（`["NAME:...","Key:=",Value,...]`）对这些"带方向线"的赋值有一个共同缺陷：
**三维点列表（Start/End、CurrentLine）无法被解析**，从而整条边界被拒。逐条尝试如下。

### 5.1 Lumped Port（Driven Modal，需要 integration line）

| 尝试 | 属性表要点 | 结果 / 报错原文 |
|---|---|---|
| 1 | `Modes:=["NAME:Modes","Mode:=",["NAME:Mode1","ModeNum:=",1,"UseIntLine:=",True,"IntLine:=",["NAME:IntLine","Start:=",["0m","0m","0m"],"End:=",["0m","0m","0.30m"]],"AlignmentGroup:=",0,"CharImp:=","Zpi"]]` | `Port 'LumpedPort1': An integration line must be defined for Lumped Ports.` |
| 2 | 去掉 `CharImp` | 同上 |
| 3 | 去掉 `Faces:=",[]` | 同上 |
| 4 | `UseIntLine:=",True` 为字符串 | 同上 |
| 5 | 点列表改用无单位数字 `["0","0","0.3"]` / float `[0.0,0.0,0.3]` / CSV 字符串 `"0, 0, 0.3"` | 同上 |
| 6 | 去掉 `NAME:IntLine` 只留 `Start/End` | 同上 |
| 7 | 用 `TerminalIDList:=[]` + `FullResistance/FullReactance`（ATK 简化式） | `A geometry selection is required for assignment.`（该式在 Driven Terminal 下也不产生激励） |

### 5.2 替代：`AutoIdentifyPorts`（ATK 官方插件同款调用）

`oModule.AutoIdentifyPorts(["NAME:Faces", fid], False, ["NAME:ReferenceConductors", "Ground"], "Port1", True)`

- 调用本身成功、端口能建（返回 `['FeedSheet_T1','Lumped Port']`），但见到的问题链：
  - 不显式给地面赋 Perfect E → `Port refinement, process hf3d error: Too few conductors were found on port Port1.
    There should be one conductor for each terminal, with one additional reference conductor.`
  - 显式给地面 Perfect E 后细化通过，**但求解出的端口阻抗就是 §2.5 那个"纯电容"**；
  - 不给参考导体（`["NAME:ReferenceConductors"]`）→ 会为两个导体各建一个端子，随即报
    `Lumped port 'Port1' must have exactly one terminal. Please delete the excess terminal(s) on this lumped port.`
    说明该 API 只支持"1 terminal + 1 reference conductor"，而端点边与导体面的键合没有建立。
- 交叉验证：把端口片向两侧各伸入臂内 0.5 mm / 1.5 mm（重叠压印）→ 求解直接失败（端口非法）。
- 交叉验证：在两臂端面各加一片 PEC 圆片（试图让端口"片对片"键合）→ 端口把两片当成两个独立导体，
  变成 2 个端子，报 `Lumped port 'Port1' must have exactly one terminal`；把圆片与臂 Unite/Imprint 之后
  又回到"端口片边落在实体面上"的原点。
- 交叉验证：网格改为**完全默认**（不加任何 Max Length 操作）→ 结果同样是间隙电容（X = −285 kΩ @144.7 MHz），
  排除"网格操作妨碍端口压印"的可能。
- 结论：这是**本机版本 COM/批处理路径**下"2D 端口片边 ↔ 实体导体面"未做压印（imprint）的系统性问题；
  同一台机器上 GUI 手工操作可完成压印，故 §7 建议 GUI 重跑为主。

### 5.3 `AssignLumpedRLC`（加感线圈原件）

| 尝试 | 结果 |
|---|---|
| `["NAME:CurrentLine",...]` 平铺 + `UseResist/UseInduct/UseCap`（ATK `atkBoundarySetup.py` 写法） | `Missing argument data.` |
| `CurrentLine:=",[...]` 嵌套 + `Resistance/Inductance/Capacitance` | `At least one of Resistance, Capacitance, or Inductance must be defined.` |
| 同上 + `RLCType:="Series"/"Serial"`、`UseResistance/UseInductance/...`、数值型/单位/纯数字 | 同上或 `Length of directed line must be greater than zero.` |
| 参照 `Examples\HFSS\Metamaterial\Dipole_On_RIS.aedt` 的真实数据模型（`'RLC Type'='Parallel'`、`UseResist=true`…）复刻 | 仍失败 |

→ 结论：本机版本的 `AssignLumpedRLC` 无法通过脚本写入有效 current line。改用 §2.3 的**等效阻抗片**（`AssignImpedance` 可用，且物理上就是"跨间隙串联阻抗"）。

### 5.4 远场 / 增益 / 效率

- `ReportSetup.GetAllCategories("Fields", ...)` 只返回 `Calculator Expressions / Design`，
  说明**本次求解没有产生远场解**（Driven Terminal 下需先 `RadSetup` 建无限球并触发远场计算）。
- `Solutions.GetAntennaParameters("Setup1 : LastAdaptive")` 直接失败（无远场数据）。
- 数值取数的正确姿势（本次摸清，供后续复用）：报告类别必须用 **`Terminal Solution Data`**
  （在模态/终端设计里写 `Modal Solution Data` 会静默创建一个**没有曲线**的空报告），
  可用物理量：`St(FeedSheet_T1,FeedSheet_T1)`、`Zt(...)`、`VSWRt(...)`、`Zot(...)`；
  取数用 `GetReportData(reportName, True)` 返回 JSON 文本；`ExportToFile` 对本版本的空报告不落盘且不报错。

---

## 6. 独立解析 / 工程数值校核（本报告的"可信数字"部分）

由于 HFSS 端口不可用，阻抗类数字改用**解析方法**给出，并给出与设计文档（`Hardware-Solution.md`）的一致性核对。
脚本：`hardware/ansys/analytic_check.py`（感应电动势法 + 传输线模型，可复跑）。

### 6.1 3.5 MHz：8 m 加感鞭的谐振加感量

经典短单极子加感：`L = 1/(ω²·C_eq)`。设计文档按 Ø3.5 mm 等效线径给出 8 m 鞭的等效电容
`C_eq = 59.9 pF`、`Xc = 748 Ω`：

```
L_base = Xc/ω = 748 / (2π×3.55e6) = 33.55 µH    （文档值 33.54 µH，一致）
```

**线圈位置的影响**（这是本次 HFSS 建模必须回答的问题：线圈在 z=1.30 m，即馈电点以上 h1=1.0 m，不是纯底部加载）。
用传输线等效模型（把天线当作特性阻抗 Z0 的线，Z0 用"未加载 8 m 鞭给出 59.9 pF"标定 → Z0 = 507 Ω），
谐振条件 `ωL = Z0·cot(βh2) − Z0·tan(βh1)`：

| 线圈位置（馈电点以上 h1） | 谐振所需 L |
|---|---|
| 0 m（纯底部加载） | **33.6 µH**（与文档 33.55 µH 吻合 → 模型标定可信） |
| 1.0 m（对应任务书 z=1.30 m，馈电片 0.30 m 高） | **37.9 µH** |
| 1.3 m | 39.5 µH |

> 结论：**把加感线圈从"底部"移到 1.3 m 反而需要更大的电感（+4 µH 左右）**，
> 因为线圈以上那段（7 m）的容抗比整根 8 m 更大，而线圈以下 1 m 的短段只能抵消其中一部分。
> 设计文档的 33.54 µH 是"底部加载"值；若结构上真的把线圈放在 1.3 m，抽头应当按 **38–40 µH** 设计，
> 否则 3.55 MHz 仍会呈容性（VSWR 偏高）。这一点是本次分析给出的、与原理图/文档需要对齐的**实际发现**。

阻抗与驻波（用文档的电阻分解：辐射电阻 R_r = 3.54 Ω、地面损耗 3 Ω、线圈损耗）：

| 线圈损耗 | 效率 η = R_r/(R_r+R_coil+R_gnd) | 说明 |
|---|---|---|
| 1 Ω（任务书给定） | 3.54/(3.54+1+3) = **46.9 %** | 若地网理想（R_gnd=0）则 78 % |
| Q=200 的实际线圈（R_coil = 748/200 = 3.74 Ω） | 3.54/(3.54+3.74+3) = **34.4 %** | 与设计文档"34%"完全一致 |

- 总输入电阻 `R_total = 3.54+3.74+3 = 10.3 Ω` → 直接接 50 Ω 的 VSWR = **4.9**（文档同结论）；
- 需要 **1:4 un-un**（10.3 → 41 Ω）：`50/10.3 = 4.86`，匝比 2.20，变换后 VSWR ≈ **1.2**；
- 4 W 时 ERP = 4 × 0.34 = **1.38 W**（与文档一致）；
- 调谐灵敏度 `dL/dh = −3.63 µH/m` → 1 µH ≈ 0.28 m 振子长度（抽头分 6 档 30–36.5 µH 合理）。

### 6.2 144 MHz：半波偶极的谐振长度与 VSWR

- 自由空间半波长：`λ/2 = (c/144.7 MHz)/2 = 1.0359 m`
- 细线端效应缩短（Schelkunoff 型）：`Δ = 0.225/ln(l/2a)`；对 l/a = 495（2 mm 半径）→ `Δ = 0.0408`
  → **谐振总长 ≈ 1.0359 × (1−0.0408) = 0.9936 m**（缩短 4.1 %）
- 即任务书选的 **0.99 m 恰好就是 144.7 MHz 的谐振长度**（0.478λ），此时 `Zin ≈ 70 + j0 Ω`：
  - VSWR(50 Ω) ≈ 1.4，`|S11| ≈ −15 dB`（模型偏短 3.6 mm，几乎无失谐）
- **长度修正（第二跑 0.95 m）的意义**：0.95 m = 0.4585λ，比谐振短 5.7 %，输入电抗迅速变负（容性），
  按经典偶极子 `dX/dl` 量级估算会落到 **−j100…−j150 Ω**，VSWR 上升明显（> 3），
  这正是"必须做长度修正/现场微调"的量化依据。

> 说明：上表 6.2 的阻抗为解析估算；**本次 HFSS 未产出该两项的仿真值**（原因见 §5）。
> 建议按 §7 重跑后再用仿真值替换。

---

## 7. 结论：原理图的馈电假设是否被验证？

| 假设（来自 RF-System.md / P6_Antenna） | 本次验证结果 |
|---|---|
| 3.5 MHz：PA 输出 50 Ω，经 1:4 un-un 匹配到 8 m 加感鞭 | **设计计算层面成立**（R_total 10.3 Ω → 1:4 变换后 VSWR ≈ 1.2）；但 **HFSS 未验证**（端口失效）。另外发现：线圈位置 1.3 m 时抽头应为 38–40 µH 而非 33.5 µH |
| 3.5 MHz：8 m 垂直极化、效率 ~34 %、4 W→ERP 1.38 W | 与文档一致（解析）；**HFSS 的效率/增益未取得** |
| 144 MHz：50 Ω 馈电、半波偶极 0.95–1.0 m | **0.99 m 即 144.7 MHz 谐振长度**（解析，缩短 4.1 %）；VSWR ≈ 1.4 合理；**HFSS 未验证** |
| 144 MHz：正交偶极（两副 90° 相位）实现水平全向 | **未仿真**（时间/端口问题；本次只做单副偶极。建议后续按 §7 优先级补） |
| VSWR 检测/保护阈值 3.0 | 由上面 VSWR 量级看阈值合理，但**阈值标定必须等仿真或实测阻抗** |

**一句话**：**"几何与边界模型已建立、求解器已跑通，但馈电端口的仿真验证未完成**。
在拿到可信的 HFSS Zin 之前，不能宣称"原理图的天线馈电假设已被仿真验证"。

---

## 8. 后续修复路径（按优先级）

1. **GUI 手工建端口**（最快）：用 `ansysedt.exe` 打开 `whip35.aedt`，交互式选中 `FeedSheet` → Assign Excitation →
   Lumped Port → 画 integration line（从地面到鞭底）；偶极同理（从一臂端到另一臂端）。
   GUI 里同样的操作会正常完成"面-导体"压印。之后用本报告的取数脚本（`extract_whip.py` / `dip144.py` 的报告部分）取数即可，
   网格已经在工程里，重算很快。
2. **改用同轴馈电 + 波端口（Wave Port）**：彻底绕开"lumped port 片-导体键合"问题；
   鞭天线从地面下方同轴馈入（内导体 0.6 mm / 外导体 1.4 mm 约 50.8 Ω），偶极可用中心同轴。
   代价：几何复杂一些，且偶极会引入同轴外皮电流（需扼流）。
3. **用 pyaedt（Python API）**：同一套 AEDT，pyaedt 的 `LumpedPort` 封装会把 integration line 和
   boundary 的 property list 组装好；本机未见 pyaedt，需 `pip install pyaedt`。
4. **降低 3.5 MHz 模型成本**：当前 295 k 四面体、30 min/次主要来自 1 mm 端口片 + 8 m 细线的大长宽比。
   建议端口片只做 1 mm 局部细化（用 `RestrictLength` 限定在端口附近 5 cm 的包围盒），其余按 λ/10 粗网格，
   可将单次求解压到 5–8 min，从而承受 6–8 个 L 值的参数扫描。
5. **完成品检清单**：每个 L 值取 `Zt` → 由 `Im(Z)=0` 插值出谐振 L；在谐振 L 上取 3.51/3.55/3.60 三点的
   Zin → `VSWR = (1+|Γ|)/(1−|Γ|)`；再补 `RadSetup` 无限球 + `Antenna Parameters` 报告取 PeakGain / RadiationEfficiency。

---

## 9. 复跑命令

```powershell
# 1) 起授权（端口 10555 的副本）
Start-Process "D:\Program Files\Ansys PLE Licensing 2025 R2\winx64\lmgrd.exe" `
  -ArgumentList '-c','"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys\ansyslmd_local.lic"','-z' `
  -WorkingDirectory "D:\Program Files\Ansys PLE Licensing 2025 R2\winx64"
# 2) 跑模型
$env:ANSYSLMD_LICENSE_FILE = "10555@localhost"
& "D:\Program Files\ANSYS Inc\v252\AnsysEM\ansysedt.exe" -ng -runscriptandexit `
  "C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys\whip35_dt.py"
& "D:\Program Files\ANSYS Inc\v252\AnsysEM\ansysedt.exe" -ng -runscriptandexit `
  "C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys\dip144.py"
# 3) 取数
& "D:\Program Files\ANSYS Inc\v252\AnsysEM\ansysedt.exe" -ng -runscriptandexit `
  "C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys\extract_whip.py"
python "C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\ansys\analytic_check.py"
```
