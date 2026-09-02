#!/usr/bin/env python3
"""固定队列 vs 新队列成对分析（同 vantage、同协议、相隔数天）。

输入两轮的 site_classification.csv，输出 results/cohort_compare/report.md：
  1. 总体分布对照（损耗 / v4only / partial / full / AAAA / AAAA-but-unreachable）
  2. 重叠站（两轮都在榜）：分类一致性矩阵 = 数天间隔下的可重复性上界
  3. 新晋站（仅新队列） vs 跌出站（仅旧队列）：IPv6 画像对比——
     "换血是否在推高整体 IPv6 水平"
用法：
  python code/analysis/cohort_compare.py \
      --fixed data/processed/2026-08-28_jp-conoha_tranco100k-20241016/site_classification.csv \
      --fresh data/processed/2026-08-31_jp-conoha_tranco100k-20260827/site_classification.csv
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LABELS = ["loading_failure", "ipv4_only", "partial", "full"]


def load(p):
    with open(p, newline="", encoding="utf-8") as f:
        return {r["site"]: r for r in csv.DictReader(f)}


def pct(n, d):
    return f"{n/d:.1%}" if d else "—"


def dist_row(name, rows):
    c = Counter(r["class_dns"] for r in rows)
    n = len(rows)
    meas = n - c["loading_failure"]
    aaaa = sum(1 for r in rows if r.get("home_AAAA") == "yes")
    abu = sum(1 for r in rows if r.get("aaaa_but_unreachable") == "yes")
    return (f"| {name} | {n:,} | {pct(c['loading_failure'], n)} | "
            f"{pct(c['ipv4_only'], meas)} | {pct(c['partial'], meas)} | "
            f"{pct(c['full'], meas)} | {pct(aaaa, meas)} | {abu:,} |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixed", required=True)
    ap.add_argument("--fresh", required=True)
    args = ap.parse_args()
    fixed, fresh = load(args.fixed), load(args.fresh)

    L = ["# 队列对照：固定（Z3Z3G, 2024-10）vs 新（W36Q9, 2026-08）", "",
         "同 vantage（jp-conoha）、同协议（首页+5内链）、相隔 3 天的两次测量。", "",
         "## 1. 总体分布（损耗/全体；其余/成功爬取站）", "",
         "| 队列 | n | 损耗 | v4only | partial | full | 首页AAAA | AAAA不可达 |",
         "|---|---|---|---|---|---|---|---|",
         dist_row("固定 2024-10", list(fixed.values())),
         dist_row("新 2026-08", list(fresh.values())), ""]

    both = sorted(set(fixed) & set(fresh))
    only_old = [fixed[s] for s in set(fixed) - set(fresh)]
    only_new = [fresh[s] for s in set(fresh) - set(fixed)]

    # 2. 重叠站一致性
    L += [f"## 2. 重叠站一致性（{len(both):,} 站，两轮相隔 3 天 = 可重复性上界）", "",
          "| 固定轮 \\ 新轮 | fail | v4only | partial | full |", "|---|---|---|---|---|"]
    agree = 0
    for a in LABELS:
        rows = [s for s in both if fixed[s]["class_dns"] == a]
        cc = Counter(fresh[s]["class_dns"] for s in rows)
        agree += cc[a]
        L.append(f"| {a} | " + " | ".join(pct(cc[b], len(rows)) for b in LABELS)
                 + f" |")
    L += ["", f"- 总一致率：**{pct(agree, len(both))}**（含 fail；"
          f"仅测量成功站：{pct(sum(1 for s in both if fixed[s]['class_dns']==fresh[s]['class_dns'] and fixed[s]['class_dns']!='loading_failure'), sum(1 for s in both if fixed[s]['class_dns']!='loading_failure' and fresh[s]['class_dns']!='loading_failure'))}）", ""]

    # 3. 新晋 vs 跌出
    L += [f"## 3. 换血分析：新晋站（{len(only_new):,}） vs 跌出站（{len(only_old):,}）", "",
          "| 组 | n | 损耗 | v4only | partial | full | 首页AAAA | AAAA不可达 |",
          "|---|---|---|---|---|---|---|---|",
          dist_row("跌出（仅旧榜）", only_old),
          dist_row("新晋（仅新榜）", only_new),
          dist_row("留存（两榜都在，新轮值）", [fresh[s] for s in both]), ""]

    out = REPO_ROOT / "results/cohort_compare/report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
