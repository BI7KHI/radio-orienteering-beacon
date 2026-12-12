import io

ROOT = r"C:\Users\Admin\Desktop\radio-orienteering-beacon"

# --- append CH224Q unused-pin audit to DATASHEET-VERIFY-V2.md ---
p = ROOT + r"\hardware\docs\DATASHEET-VERIFY-V2.md"
t = io.open(p, encoding="utf-8").read()
add = """

### 1.2.1 CH224Q 未连接引脚核对（NC 标识与手册要求，2026-12-12）

CH224Q（U13）当前未连接引脚：**2/3/4/5/10**，均已在原理图中放置 **No-Connect（`NO_CONNECT=yes`）** 标识（源文件逐脚核对；DRC 无 `CHECKFLOATPIN`）。

| 脚 | 名称 | 当前处理 | 手册要求/说明 | 结论 |
|---|---|---|---|---|
| 1 | VHV | → `USB_VBUS`（C59 1 µF 到 GND） | 工作电源输入，外接 1 µF 对地（注意耐压） | ✔ |
| 8 | VBUS | → `USB_VBUS`（与 VHV 同网） | **电压检测输入，需要短接至 VHV** | ✔ |
| 9 | CFG1 | → `CFG1_C` → R54 24 kΩ → GND | 表 5-1：24 kΩ = 请求 12 V | ✔ |
| 2 | CFG2/SCL | **NC** | 单电阻配置时 **CFG2、CFG3 可悬空**（不用 I²C 配置时） | ✔ |
| 3 | CFG3/SDA | **NC** | 同上 | ✔ |
| 10 | PG | **NC** | 开漏 Power Good 输出（低有效）；不使用时悬空可接受，参考原理图中也未接 | ✔ |
| 4 | DP | **NC** | 参考原理图中 DP/DM 接到 Type-C 的 D+/D−（用于 BC1.2 等协议检测） | ⚠ 与参考图有偏差（见下） |
| 5 | DM | **NC** | 同上 | ⚠ 与参考图有偏差（见下） |
| 11 | EP | → GND | 散热底板/公共地 | ✔ |

> **DP/DM 说明**：PD 握手走 CC1/CC2，DP/DM 悬空**不影响** PD 12 V 请求；但若插入仅支持 BC1.2 的非 PD 充电器，CH224 无法做 D+/D− 检测（会停留在 5 V，安全）。若要与参考原理图完全一致并兼容 BC1.2，可把 J10 的 A6/A7（D+/D−）接到 U13.4/U13.5 并去掉 J10 的 NC 标识——这会改变充电口数据线用途，属设计取舍，待确认后再改。
"""
anchor = "## 2. 原异常清单（P-01…P-19）处置状态"
if "### 1.2.1 CH224Q 未连接引脚核对" not in t and anchor in t:
    t = t.replace(anchor, add + "\n" + anchor)
    io.open(p, "w", encoding="utf-8").write(t)
    print("V2 doc: CH224Q NC audit added")

# --- AUDIT round-20 ---
p = ROOT + r"\hardware\docs\AUDIT.md"
t = io.open(p, encoding="utf-8").read()
add2 = """

---

## 第 20 轮：CH224Q 未连接引脚（NC）核对（2026-12-12）

- U13 未连接引脚 **2(CFG2/SCL)、3(CFG3/SDA)、4(DP)、5(DM)、10(PG)** 均已有 **No-Connect** 标识（源文件 `NO_CONNECT=yes`；DRC 无 `CHECKFLOATPIN`）；
- 手册核对：CFG2/CFG3 单电阻配置可悬空 ✔；PG 开漏未用可悬空 ✔；**DP/DM 在参考原理图中接 Type-C D+/D−**，当前保留 NC 属"PD-only"取舍（PD 走 CC 不受影响，BC1.2 不可用）；
- 其余：VHV/VBUS 同接 `USB_VBUS`（手册要求短接）✔；CFG1 24 kΩ→12 V ✔；EP→GND ✔；C59 1 µF 在 VHV 对地 ✔。
- 本轮不改图；DP/DM 是否接 J10 D+/D− 待确认。
"""
if "第 20 轮" not in t:
    io.open(p, "w", encoding="utf-8").write(t.rstrip() + add2)
    print("AUDIT round-20 appended")
