#!/usr/bin/env python3
"""lceda-eda skill 的自我迭代工具：记录观察 → 汇总 → 提升为规则。

用法：
  python obs.py add --project "XT30 POE Adaptor" --tag layout/hole \
      --observed "4 个定位孔，3.9mm，无网络，多层" --evidence "PcbInfoFile: 挖槽区域 4"
  python obs.py report
  python obs.py promote --tag layout/hole --rule "定位孔：四角对称、直径 3.2–3.9mm、无网络、多层槽孔" --confidence high

设计：
  - observations.jsonl 只追加，永不改写（审计轨迹）。
  - rules.json 存已提升的规则，带证据工程列表与首次/最近命中时间。
  - 同一 tag 在 >=3 个不同工程出现，才建议提升（promote 会提示，但不强制）。
"""
import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OBS = BASE / "observations.jsonl"
RULES = BASE / "rules.json"


def _now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _read_obs():
    if not OBS.exists():
        return []
    out = []
    for line in OBS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def _read_rules():
    if not RULES.exists():
        return {"version": 0, "updated": None, "rules": []}
    return json.loads(RULES.read_text(encoding="utf-8"))


def _write_rules(data):
    data["version"] = data.get("version", 0) + 1
    data["updated"] = _now()
    RULES.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_add(args):
    rec = {
        "ts": _now(),
        "project": args.project,
        "tag": args.tag,
        "observed": args.observed,
        "evidence": args.evidence or "",
        "status": "pending",
    }
    with OBS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"recorded: [{args.tag}] {args.observed}")
    return 0


def cmd_report(args):
    obs = _read_obs()
    rules = _read_rules()
    promoted = {r["tag"] for r in rules.get("rules", [])}
    print(f"observations: {len(obs)}   rules: {len(rules.get('rules', []))}   "
          f"version: {rules.get('version')}")
    if not obs:
        return 0
    by_tag = {}
    for o in obs:
        by_tag.setdefault(o.get("tag", "?"), []).append(o)
    print("\n按 tag 聚合（工程数 / 条数 / 是否已提升）：")
    for tag, items in sorted(by_tag.items(), key=lambda kv: -len({i.get("project") for i in kv[1]})):
        projects = sorted({i.get("project") for i in items})
        mark = "已提升" if tag in promoted else ("候选" if len(projects) >= 3 else "")
        print(f"  {tag:<24} {len(projects):>2} 工程 {len(items):>3} 条  {mark}")
    cands = [t for t, its in by_tag.items()
             if len({i.get("project") for i in its}) >= 3 and t not in promoted]
    if cands:
        print("\n可提升的候选（≥3 个工程）：")
        for t in cands:
            print(f"  - {t}")
    return 0


def cmd_promote(args):
    obs = [o for o in _read_obs() if o.get("tag") == args.tag]
    if not obs and not args.rule:
        print(f"no observations for tag {args.tag}", file=sys.stderr)
        return 1
    projects = sorted({o.get("project") for o in obs})
    rules = _read_rules()
    existing = next((r for r in rules.get("rules", []) if r["tag"] == args.tag), None)
    if existing:
        existing["rule"] = args.rule or existing["rule"]
        existing["confidence"] = args.confidence
        existing["projects"] = sorted(set(existing.get("projects", [])) | set(projects))
        existing["updated"] = _now()
        action = "updated"
    else:
        rules.setdefault("rules", []).append({
            "id": f"R{len(rules.get('rules', [])) + 1:03d}",
            "tag": args.tag,
            "rule": args.rule,
            "confidence": args.confidence,
            "projects": projects,
            "evidence_count": len(obs),
            "created": _now(),
            "updated": _now(),
        })
        action = "added"
    _write_rules(rules)
    print(f"{action} rule for [{args.tag}] from {len(projects)} project(s): {len(obs)} observation(s)")
    return 0


def main():
    p = argparse.ArgumentParser(description="lceda-eda skill observation loop")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add")
    a.add_argument("--project", required=True)
    a.add_argument("--tag", required=True)
    a.add_argument("--observed", required=True)
    a.add_argument("--evidence", default="")
    a.set_defaults(func=cmd_add)

    r = sub.add_parser("report")
    r.set_defaults(func=cmd_report)

    m = sub.add_parser("promote")
    m.add_argument("--tag", required=True)
    m.add_argument("--rule", required=True)
    m.add_argument("--confidence", default="medium", choices=["low", "medium", "high"])
    m.set_defaults(func=cmd_promote)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
