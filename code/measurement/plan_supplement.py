#!/usr/bin/env python3
"""递补计划：loading-failure 的站点按序从递补池补位（CLAUDE.md §3）。

规则：只替换「纯失败」站（首页完全没加载出来的）；部分加载(load_incomplete)算已测量。
每国失败 k 个 → 从该国递补池按 in_country_pos 顺序取前 k 个未用过的。
输出：
  data/processed/<run名>/supplement_targets.csv   可直接喂给 measure.py 的目标 CSV
  data/processed/<run名>/replacement_map.csv      失败站 → 替补站 对应表
用法：
  python code/measurement/plan_supplement.py --run-dir data/raw/<run名> \\
      --backup data/external/ipv6-target-lists-20260827/dataset/sites_backup_10000_cnfixed.csv
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--backup", required=True, help="递补池 CSV")
    args = ap.parse_args()
    run_dir = Path(args.run_dir)

    measured = {r["site"] for r in read_csv(run_dir / "resources.csv")}
    failures = [r for r in read_csv(run_dir / "failures.csv")
                if r["site"] not in measured]          # 纯失败才替换
    # 同站多条失败去重
    seen, pure_failures = set(), []
    for r in failures:
        if r["site"] not in seen:
            seen.add(r["site"])
            pure_failures.append(r)

    backup = read_csv(Path(args.backup))
    by_country = defaultdict(list)
    for r in backup:
        by_country[r["country"]].append(r)
    for c in by_country:                               # 递补池按国内序号排序
        by_country[c].sort(key=lambda r: int(r["in_country_pos"]))

    used = set()                                        # 已被本轮或既往递补占用
    proc_dir = REPO_ROOT / "data/processed" / run_dir.name
    prev_map = proc_dir / "replacement_map.csv"
    if prev_map.exists():
        used.update(r["replacement"] for r in read_csv(prev_map))

    supplements, mapping = [], []
    for fr in pure_failures:
        c = fr["country"]
        pool = [b for b in by_country.get(c, []) if b["domain"] not in used]
        if not pool:
            mapping.append({"failed_site": fr["site"], "country": c,
                            "replacement": "", "note": "backup_pool_exhausted"})
            continue
        rep = pool[0]
        used.add(rep["domain"])
        supplements.append(rep)
        mapping.append({"failed_site": fr["site"], "country": c,
                        "replacement": rep["domain"], "note": ""})

    proc_dir.mkdir(parents=True, exist_ok=True)
    if supplements:
        with open(proc_dir / "supplement_targets.csv", "w", newline="",
                  encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(supplements[0].keys()))
            w.writeheader()
            w.writerows(supplements)
    with open(prev_map, "a" if prev_map.exists() else "w", newline="",
              encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["failed_site", "country",
                                          "replacement", "note"])
        if f.tell() == 0:
            w.writeheader()
        w.writerows(mapping)

    print(f"pure failures: {len(pure_failures)}, supplements: {len(supplements)}")
    print(f"-> {proc_dir/'supplement_targets.csv'}")
    print(f"下一步：measure.py --targets {proc_dir/'supplement_targets.csv'} "
          f"--out-dir {run_dir}（追加到同一目录）")


if __name__ == "__main__":
    main()
