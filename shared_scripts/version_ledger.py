# -*- coding: utf-8 -*-
"""工位3 · 跨版本镜头复用率台账
用法: python version_ledger.py --job_spec <job_spec.json> --ledger <version_ledger.md>
读取 <PROJECT_ROOT>/03_自动剪辑/*/_work/job_spec_*.json（或指定单个），
统计每个源素材被多少条版本复用，输出/更新 version_ledger.md 表格。
"""
import argparse
import glob
import json
import os
import re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def collect(specs):
    usage = defaultdict(list)  # src_basename -> [(job_id, shot_index)]
    for sp in specs:
        try:
            d = json.load(open(sp, encoding="utf-8"))
        except Exception:
            continue
        jid = d.get("job_id") or os.path.basename(os.path.dirname(os.path.dirname(sp)))
        for i, s in enumerate(d.get("shots", [])):
            usage[os.path.basename(s["src"]).lower()].append(jid)
    return usage


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job_spec", default=None)
    ap.add_argument("--ledger", default=os.path.join(ROOT, "03_自动剪辑", "version_ledger.md"))
    args = ap.parse_args()

    specs = []
    if args.job_spec:
        specs = [args.job_spec]
    else:
        specs = sorted(glob.glob(os.path.join(ROOT, "03_自动剪辑", "*", "_work", "job_spec_*.json")))
        if not specs:
            specs = sorted(glob.glob(os.path.join(ROOT, "03_自动剪辑", "_work", "job_spec_*.json")))

    usage = collect(specs)
    lines = ["# 跨版本镜头复用台账（自动生成）", "",
             f"> 生成自 {len(specs)} 份 job_spec；复用率 = 该素材出现的不同版本数 / 版本总数", "",
             "| 素材 | 出现版本数 | 出现版本 |", "|---|---:|---|"]
    for src, jids in sorted(usage.items(), key=lambda kv: (-len(set(kv[1])), kv[0])):
        uniq = sorted(set(jids))
        lines.append(f"| {src} | {len(uniq)} | {', '.join(uniq)} |")
    os.makedirs(os.path.dirname(args.ledger), exist_ok=True)
    open(args.ledger, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("ledger ->", args.ledger, "| unique sources:", len(usage))


if __name__ == "__main__":
    main()
