#!/usr/bin/env python3
"""生成 Tranco 100k 目标清单（两种模式）。

模式 A（默认）——固定队列（纵向）：站点集合与顺序 = 原论文数据的
site_rank_failure.csv（Tranco 2024-10-16，ID Z3Z3G，rank 0 起）。
全部 100k 站都测（含他们当年爬失败的——现在可能已恢复）。

模式 B（--tranco-csv）——新队列（当下生态）：从 Tranco 官方 top-1m.csv
（rank,domain，rank 1 起）取前 --top 个，组织方式与原论文一致。
榜单来源与 list ID 记录在对应 data/external/tranco-*/SOURCE.md。

输出列对齐 measure.py 约定：domain,country,in_country_pos
  country       = "Tranco"（A）/ "Tranco2026"（B，可用 --label 覆盖）
  in_country_pos = 1 起的名次
用法：
  python code/measurement/make_tranco_targets.py                       # 模式 A
  python code/measurement/make_tranco_targets.py \\
      --tranco-csv data/external/tranco-20260827/top-1m.csv --top 100000  # 模式 B
"""
import argparse
import csv
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA = REPO_ROOT / "data/external/ipv6-nonbinary-adoption-server-20241016"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", default="2024-11-15",
                    help="模式 A：取哪一轮的 site_rank_failure.csv（三轮站点集合相同）")
    ap.add_argument("--tranco-csv", default="",
                    help="模式 B：Tranco 官方 top-1m.csv 路径（rank,domain 无表头）")
    ap.add_argument("--top", type=int, default=100_000, help="模式 B：取前 N 站")
    ap.add_argument("--label", default="", help="country 列取值（默认按模式定）")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    if args.tranco_csv:                                   # 模式 B：新队列
        label = args.label or "Tranco2026"
        stem = Path(args.tranco_csv).parent.name.replace("tranco-", "")
        out = Path(args.out or REPO_ROOT / f"data/processed/tranco100k_{stem}.csv")
        rows = []
        with open(args.tranco_csv, newline="", encoding="utf-8") as f:
            for rank, domain in csv.reader(f):
                if int(rank) > args.top:
                    break
                rows.append({"domain": domain, "country": label,
                             "in_country_pos": int(rank)})
    else:                                                 # 模式 A：固定队列
        label = args.label or "Tranco"
        out = Path(args.out or REPO_ROOT / "data/processed/tranco100k_20241016.csv")
        rows = []
        with open(DATA / args.round / "site_rank_failure.csv",
                  newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                rows.append({"domain": r["site"], "country": label,
                             "in_country_pos": int(r["rank"]) + 1})

    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=["domain", "country", "in_country_pos"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} sites -> {out}")


if __name__ == "__main__":
    main()
