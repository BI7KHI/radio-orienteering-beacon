import io

p = r"C:\Users\Admin\Desktop\radio-orienteering-beacon\hardware\docs\AUDIT.md"
t = io.open(p, encoding="utf-8").read()
add = """

---

## 第 18 轮：人工排布 R1 的网表/电气检查（2026-12-12）

用户手动重排 P1/P2/P3/P5 后，按"逐脚网表 diff + DRC + validate + 重叠 + 间距扫描"复核（详见 `hardware/docs/LAYOUT-CHECK-R1.md`）。

**发现并修复**：
1. **P1→P2 断线（真实电气错误）**：Q11.D（`+12V_IN`）与 F1.1 之间断开，出现单脚网与自动名网络；已重建 P1 短桩、清理 P2 重复线并补 F1.1→`+12V_IN` 连线；
2. P2 F1 两侧重复/重叠线组（`$1N1040/$1N1041`）删除；
3. P1 `BAT_B+`/`BAT_B-` 两条长线组 ONENETNAME（手工合并导致多命名）——重建网络标签后消除；
4. P5 `RC_FILT` 重复标签删除。

**复核结果**：532 脚逐脚比对仅 C58/R46 两处无极性器件引脚对调（等价）；NC 集合不变；**102 网络 / 0 单脚网**；DRC 仅 1 条 `ATTRMATCHCODE`（预期）；6 页 validate 0；器件重叠 0；间距扫描——不同网络引脚 <10 单位 **0 对**、不同网络线端 <5 单位 **0 对**。

**其它**：P1 被改为 A3（其余页 A4），标题栏 P1 版本被重置 V1.0，已统一回 **V2.1**；P2 手写"9.8 h on 12V 7Ah"为另一负载口径，仅备注。
"""
if "第 18 轮" not in t:
    io.open(p, "w", encoding="utf-8").write(t.rstrip() + add)
    print("AUDIT round-18 appended")
