#!/usr/bin/env python3
"""从原论文数据生成 Tranco 100k 目标清单（2026 时间点复现测量用）。

按他们的数据集组织：站点集合与顺序 = site_rank_failure.csv（Tranco 2024-10-16，
ID Z3Z3G，rank 0 起）。全部 100k 站都测（含他们当年爬失败的——现在可能已恢复）。
输出列对齐 measure.py 约定：domain,country,in_country_pos
  country       = "Tranco"（单组，classify.py 汇总时作为一个整体）
  in_country_pos = 原 rank + 1（转 1 起，与我们数据集口径一致）
用法：
  python code/measurement/make_tranco_targets.py \\
      [--round 2024-11-15] [--out data/processed/tranco100k_20241016.csv]
"""
import argparse
import csv
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA = REPO_ROOT / "data/external/ipv6-nonbinary-adoption-server-20241016"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", default="2024-11-15",
                    help="取哪一轮的 site_rank_failure.csv（三轮站点集合相同）")
    ap.add_argument("--out", default=str(REPO_ROOT
                                         / "data/processed/tranco100k_20241016.csv"))
    args = ap.parse_args()

    src = DATA / args.round / "site_rank_failure.csv"
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(src, newline="", encoding="utf-8") as f, \
         open(out, "w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=["domain", "country", "in_country_pos"])
        w.writeheader()
        for r in csv.DictReader(f):
            w.writerow({"domain": r["site"], "country": "Tranco",
                        "in_country_pos": int(r["rank"]) + 1})
            n += 1
    print(f"{n} sites -> {out}")


if __name__ == "__main__":
    main()
