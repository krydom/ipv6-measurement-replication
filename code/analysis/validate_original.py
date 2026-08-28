#!/usr/bin/env python3
"""原论文数据离线校验（CLAUDE.md §5.4 用途 1）。

用我们 classify.py 的判定逻辑，在原作者发布的 DNS 快照上重算
full / partial / unavailable / loading-failure，然后：
  1) 对表论文汇总数字：首页 AAAA 42.4%，full 12.6%，partial 29.8%，损耗 16.8%；
  2) 逐站对比他们的官方 full 清单（ipv6_full_he_outcome.csv）→ precision/recall。

判定逻辑（与 classify.py 的 class_dns 一致，AAAA 存在性口径）：
  loading_failure  site_rank_failure.failure_reason 非空
  unavailable      首页（root_fqdn）无 AAAA
  full             首页有 AAAA 且全部依赖 fqdn 都有 AAAA
  partial          首页有 AAAA 但存在无 AAAA 的依赖
依赖集合分别用 site_dependencies.csv（首页+5 内链）与 *_noclick.csv（仅首页）各算一遍，
以确认论文口径。fqdn 未出现在 fqdn_ip_asn_org.csv 中视为无 AAAA（解析失败）。

用法：
  python code/analysis/validate_original.py [--rounds 2024-11-15 2025-04-15 2025-07-23]
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA = REPO_ROOT / "data/external/ipv6-nonbinary-adoption-server-20241016"
PAPER = {"aaaa": 0.424, "full": 0.126, "partial": 0.298, "loss": 0.168}


def load_round(rdir):
    fqdn_v6 = set()
    with open(rdir / "fqdn_ip_asn_org.csv", newline="", encoding="utf-8") as f:
        for r in csv.reader(f):
            if len(r) >= 2 and ":" in r[1]:
                fqdn_v6.add(r[0])
    sites, failed = [], set()
    with open(rdir / "site_rank_failure.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sites.append(r["site"])
            if r["failure_reason"].strip():
                failed.add(r["site"])
    root = {}
    with open(rdir / "site_root_fqdn.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            root[r["site"]] = r["root_fqdn"]
    return fqdn_v6, sites, failed, root


def load_deps(path):
    deps = defaultdict(set)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.reader(f):
            if len(r) >= 2 and r[0] != "site":
                deps[r[0]].add(r[1])
    return deps


def classify_round(sites, failed, root, deps, fqdn_v6):
    counts = {"loading_failure": 0, "unavailable": 0, "full": 0, "partial": 0}
    full_sites = set()
    for s in sites:
        if s in failed:
            counts["loading_failure"] += 1
            continue
        home = root.get(s, s)
        if home not in fqdn_v6:
            counts["unavailable"] += 1
        elif all(d in fqdn_v6 for d in deps.get(s, {home})):
            counts["full"] += 1
            full_sites.add(s)
        else:
            counts["partial"] += 1
    return counts, full_sites


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", nargs="+",
                    default=["2024-11-15", "2025-04-15", "2025-07-23"])
    args = ap.parse_args()

    lines = ["# 原论文数据离线校验（分类逻辑重放）", "",
             f"论文基线：首页 AAAA {PAPER['aaaa']:.1%} ｜ full {PAPER['full']:.1%} ｜ "
             f"partial {PAPER['partial']:.1%} ｜ 损耗 {PAPER['loss']:.1%}", ""]

    for rd in args.rounds:
        rdir = DATA / rd
        print(f"== {rd} ==", flush=True)
        fqdn_v6, sites, failed, root = load_round(rdir)
        n = len(sites)
        their_full = set()
        with open(rdir / "ipv6_full_he_outcome.csv", newline="",
                  encoding="utf-8") as f:
            their_full = {r["site"] for r in csv.DictReader(f)}

        lines += [f"## 轮次 {rd}（{n:,} 站，他们的 full 清单 {len(their_full):,} 站）",
                  "",
                  "（损耗以全体站为分母；其余四列以成功爬取站为分母 = 论文口径）", "",
                  "| 依赖口径 | 损耗(/全体) | unavailable | partial | full | "
                  "首页AAAA | vs官方full清单 P / R |",
                  "|---|---|---|---|---|---|---|"]
        for label, dep_file in (("首页+5内链", "site_dependencies.csv"),
                                ("仅首页", "site_dependencies_noclick.csv")):
            deps = load_deps(rdir / dep_file)
            c, ours_full = classify_round(sites, failed, root, deps, fqdn_v6)
            aaaa = c["full"] + c["partial"]
            tp = len(ours_full & their_full)
            prec = tp / len(ours_full) if ours_full else 0
            rec = tp / len(their_full) if their_full else 0
            meas = n - c["loading_failure"]              # 论文口径分母 = 成功爬取站
            lines.append(
                f"| {label} | {c['loading_failure']/n:.1%} | "
                f"{c['unavailable']/meas:.1%} | {c['partial']/meas:.1%} | "
                f"{c['full']/meas:.1%} | {aaaa/meas:.1%} | "
                f"**{prec:.1%} / {rec:.1%}** |")
            print(f"  [{label}] " + " ".join(f"{k}={v/n:.1%}" for k, v in c.items())
                  + f"  P={prec:.1%} R={rec:.1%}", flush=True)
        lines.append("")

    out = REPO_ROOT / "results/original_paper_validation/report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
