#!/usr/bin/env python3
"""Integrate ANSYS results into the design spec / antenna doc / README."""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "hardware", "docs")


def patch(path, old, new, must=True):
    t = io.open(path, encoding="utf-8").read()
    if old not in t:
        if must:
            print("!! pattern not found in", os.path.basename(path), "->", old[:60])
        return
    t = t.replace(old, new)
    io.open(path, "w", encoding="utf-8").write(t)
    print("patched", os.path.basename(path))


# 1) design spec §12
patch(os.path.join(DOCS, "SCHEMATIC-DESIGN-SPEC.md"),
      """## 12. 仿真验证

- 本机 ANSYS Electronics Desktop 2025 R2（`D:\\Program Files\\ANSYS Inc\\v252`）已确认可脚本化运行（IronPython 2.7）。
- 正在做：8 m 加感鞭 HFSS 输入阻抗/效率（L 参数扫描，找谐振 L）、144 MHz 偶极谐振长度与 VSWR。
- 结果将写入 `hardware/docs/ANSYS-SIM.md`（本轮未完成，见 §14 待办）。""",
      """## 12. 仿真验证（详见 `hardware/docs/ANSYS-SIM.md`）

ANSYS Electronics Desktop 2025 R2 已打通（授权端口 1055 在 Windows 保留段内，改用 10555 本地许可服务；IronPython 2.7 批处理）。

| 模型 | 求解状态 | 结果可信度 |
|---|---|---|
| `whip35.aedt`（8 m 鞭 + 20 m PEC 地 + z=1.30 m 加感片） | ✅ 求解完成（228k→295k 四面体，2 个自适应步收敛，1.83 M 未知量，~30 min） | ⚠ lumped port 与导体未键合（实测呈 ~0.09 pF 串联电容），**Zin/效率/增益不可用** |
| `dip144.aedt`（0.99 m 偶极，r=2 mm） | ✅ 144.5/144.7/144.9 MHz 三频点全部收敛（<2 min） | ⚠ 同一端口问题（~3 fF 间隙电容），Zin 不可用 |

**解析/工程校核（可信，脚本 `analytic_check.py` 可复跑）**：
- 3.5 MHz 加感鞭：**纯底部加载谐振 L = 33.55 µH**（与设计文档 33.54 µH 一致）；若线圈上移到馈电点以上 1.0 m（模型中 z=1.30 m）→ 谐振需 **37.9 µH**，1.3 m 处需 **39.5 µH**（即**线圈上移需 +4 µH 量级**）；η：Rcoil=1 Ω → 46.9 %，Q=200 实际线圈 → **34.4 %**（与 RF-CALC 32.6 % 一致）；R_total≈10.3 Ω → 直连 50 Ω VSWR **4.9**，1:4 un-un（匝比 2.20）后 **≈1.2**。
- 144 MHz 偶极：λ/2=1.0359 m，缩短系数 4.1 % → **谐振总长 0.9936 m**（任务 0.99 m 正在谐振点），Zin≈70 Ω，VSWR≈**1.4**，|S11|≈−15 dB；0.95 m 则明显容性失谐（VSWR>3）。
- 结论：**原理图馈电假设在"设计计算"层自洽**，但"仿真已验证"不能给——需按 ANSYS-SIM §7 在 GUI 手工建 integration line 重跑（网格已在工程内）或改同轴+波端口。""")

# 2) R-14 status
patch(os.path.join(DOCS, "SCHEMATIC-DESIGN-SPEC.md"),
      "| R-14 | 🟡 中 | ANSYS 仿真未完成 | 完成 HFSS 鞭天线/偶极仿真并写 `ANSYS-SIM.md` |",
      "| R-14 | 🟡 中 | HFSS 两模型已求解，但 lumped port 未与导体键合（AEDT 2025 R2 批处理限制）→ Zin/效率/增益不可信 | GUI 手工画 integration line 重跑（网格已存），或改同轴馈电+波端口 |")

# 3) antenna doc: coil position + dipole verification
patch(os.path.join(DOCS, "ANTENNA-SELECTION.md"),
      """> 灵敏度：**1 µH ≈ 0.26 m 杆长**（8 m 处），所以必须做**抽头**，不能焊死。""",
      """> 灵敏度：**1 µH ≈ 0.26 m 杆长**（8 m 处），所以必须做**抽头**，不能焊死。
>
> **线圈位置的影响（ANSYS 解析校核）**：以上 L 值对应"线圈在馈电点/底部"。若把线圈抬到馈电点以上 1.0–1.3 m（便于架设），谐振所需 L 增加到 **37.9–39.5 µH（8 m 杆）**；即**线圈上移约需 +4 µH**，抽头表按实际安装高度重标定。""")

patch(os.path.join(DOCS, "ANTENNA-SELECTION.md"),
      """- 总长 **996 mm**（每臂 **498 mm**）@144.7 MHz；144.5/144.9 MHz 分别 997/995 mm；""",
      """- 总长 **996 mm**（每臂 **498 mm**）@144.7 MHz；144.5/144.9 MHz 分别 997/995 mm；
- ANSYS 解析校核：λ/2=1.0359 m，端部缩短系数 4.1 % → 谐振总长 **0.9936 m**，Zin≈**70 Ω**、VSWR≈**1.4**、|S11|≈−15 dB（0.95 m 会容性失谐，VSWR>3）；""")

# 4) README docs table
p = os.path.join(ROOT, "README.md")
t = io.open(p, encoding="utf-8").read()
row = "| [`hardware/docs/ANSYS-SIM.md`](hardware/docs/ANSYS-SIM.md) | ANSYS HFSS 建模/求解记录、端口问题排查、解析校核（授权 10555 复跑步骤） |\n"
if "ANSYS-SIM.md" not in t:
    anchor = "| [`hardware/bom/BUDGET.md`](hardware/bom/BUDGET.md)"
    t = t.replace(anchor, row + anchor)
    io.open(p, "w", encoding="utf-8").write(t)
    print("patched README")
