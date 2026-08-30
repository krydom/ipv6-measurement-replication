#!/usr/bin/env python3
"""纵向分析：原论文三轮（2024-11 / 2025-04 / 2025-07）+ 我们的 2026 时间点。

输入：
  原论文数据（DUA，本地）：每轮 site_rank_failure / site_root_fqdn / site_dependencies / fqdn_ip_asn_org
  我们的 2026 点：data/processed/<run>/site_classification.csv（全口径 = 首页+5内链，与原论文同）
  可选：data/raw/<run>/failure_verdicts.csv（死亡判定阶梯，见 verify_failures.py）
输出（results/longitudinal/）：
  trajectories.csv      每站四点状态 + 2026 失败判定
  report.md             四点分布 / 平衡面板转移矩阵 / 流失偏差检验 / 死亡分类
状态标签统一为：fail（加载失败）/ v4only / partial / full。
用法：
  python code/analysis/longitudinal.py --run-dir data/raw/2026-08-28_jp-conoha_tranco100k-20241016
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "code/analysis"))
from validate_original import DATA, load_round, load_deps   # noqa: E402

ROUNDS = ["2024-11-15", "2025-04-15", "2025-07-23"]
LABELS = ["fail", "v4only", "partial", "full"]
OURS = {"loading_failure": "fail", "ipv4_only": "v4only",
        "partial": "partial", "full": "full"}


def their_round_classes(rd):
    """原论文某轮的每站状态（首页+5内链口径，与 validate_original 逻辑一致）。"""
    rdir = DATA / rd
    fqdn_v6, sites, failed, root = load_round(rdir)
    deps = load_deps(rdir / "site_dependencies.csv")
    out = {}
    for s in sites:
        if s in failed:
            out[s] = "fail"
            continue
        home = root.get(s, s)
        if home not in fqdn_v6:
            out[s] = "v4only"
        elif all(d in fqdn_v6 for d in deps.get(s, {home})):
            out[s] = "full"
        else:
            out[s] = "partial"
    return out, sites


def read_csv(p):
    p = Path(p)
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pct(n, d):
    return f"{n/d:.1%}" if d else "—"


def dist_line(name, labels_by_site, sites):
    c = Counter(labels_by_site.get(s, "fail") for s in sites)
    n = len(sites)
    meas = n - c["fail"]
    return (f"| {name} | {pct(c['fail'], n)} | {pct(c['v4only'], meas)} | "
            f"{pct(c['partial'], meas)} | {pct(c['full'], meas)} | "
            f"{pct(c['partial'] + c['full'], meas)} |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run_name = Path(args.run_dir).name

    print("loading original rounds...", flush=True)
    theirs = {}
    for rd in ROUNDS:
        theirs[rd], sites = their_round_classes(rd)
        print(f"  {rd}: {Counter(theirs[rd].values())}", flush=True)

    ours_rows = read_csv(REPO_ROOT / "data/processed" / run_name
                         / "site_classification.csv")
    if not ours_rows:
        sys.exit("run classify.py first")
    ours = {r["site"]: OURS.get(r["class_dns"], "fail") for r in ours_rows}
    ours_reach = {r["site"]: OURS.get(r["class_reach"], r["class_reach"])
                  for r in ours_rows}
    ours_reason = {r["site"]: r["failure_reason"] for r in ours_rows}
    verdicts = {r["site"]: r["failure_verdict"]
                for r in read_csv(Path(args.run_dir) / "failure_verdicts.csv")}
    OUR_RD = "2026-08"
    all_rounds = ROUNDS + [OUR_RD]

    # ---- 轨迹表 ----
    out_dir = REPO_ROOT / "results/longitudinal"
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "trajectories.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["site", "rank"] + all_rounds
                   + ["reach_2026", "failure_reason_2026", "verdict_2026"])
        for i, s in enumerate(sites):
            w.writerow([s, i + 1] + [theirs[rd].get(s, "fail") for rd in ROUNDS]
                       + [ours.get(s, "fail"), ours_reach.get(s, ""),
                          ours_reason.get(s, ""), verdicts.get(s, "")])

    L = [f"# 纵向分析：Tranco 固定队列（Z3Z3G）四个时间点", "",
         f"站点集合 = 原论文 100k；2026-08 = 我们的 `{run_name}`（首页+5内链，同口径）。", ""]

    # ---- 1. 四点分布（论文口径分母 = 成功爬取站）----
    L += ["## 1. 四点分布（全体 100k；损耗/全体，其余/成功爬取站）", "",
          "| 轮次 | 损耗 | v4only | partial | full | 首页AAAA |", "|---|---|---|---|---|---|"]
    for rd in ROUNDS:
        L.append(dist_line(rd, theirs[rd], sites))
    L.append(dist_line(OUR_RD + "（class_dns）", ours, sites))
    L.append(dist_line(OUR_RD + "（class_reach）", ours_reach, sites))
    L.append("")

    # ---- 2. 平衡面板 ----
    panel = [s for s in sites
             if all(theirs[rd].get(s) != "fail" for rd in ROUNDS)
             and ours.get(s, "fail") != "fail"]
    L += [f"## 2. 平衡面板（四轮全部成功：{len(panel):,} 站 = {len(panel)/len(sites):.1%}）", "",
          "| 轮次 | v4only | partial | full | 首页AAAA |", "|---|---|---|---|---|"]
    for rd in ROUNDS:
        c = Counter(theirs[rd][s] for s in panel)
        L.append(f"| {rd} | {pct(c['v4only'], len(panel))} | {pct(c['partial'], len(panel))} | "
                 f"{pct(c['full'], len(panel))} | {pct(c['partial']+c['full'], len(panel))} |")
    c = Counter(ours[s] for s in panel)
    L.append(f"| {OUR_RD} | {pct(c['v4only'], len(panel))} | {pct(c['partial'], len(panel))} | "
             f"{pct(c['full'], len(panel))} | {pct(c['partial']+c['full'], len(panel))} |")
    L.append("")

    def transition(src, dst, title, note=""):
        out = [f"### 转移矩阵 {title}（平衡面板，行=起点，列=终点，行内占比）{note}", "",
               "| 起点 \\ 终点 | v4only | partial | full | n |", "|---|---|---|---|---|"]
        for lab in ["v4only", "partial", "full"]:
            rows = [s for s in panel if src[s] == lab]
            cc = Counter(dst[s] for s in rows)
            out.append(f"| {lab} | {pct(cc['v4only'], len(rows))} | {pct(cc['partial'], len(rows))} | "
                       f"{pct(cc['full'], len(rows))} | {len(rows):,} |")
        return out + [""]

    # 噪声基线：原论文相邻两轮（同一爬虫、同一 vantage）的转移——衡量分类本身的抖动
    L += ["**噪声基线（原论文自身相邻两轮）**：full 是刀锋分类（任一资源域名无 AAAA 即降级，"
          "且 5 内链每轮随机），先看他们自己两轮之间抖多少，再解读我们的转移。", ""]
    L += transition(theirs[ROUNDS[0]], theirs[ROUNDS[1]], "2024-11 → 2025-04（5 个月，原论文内部）")
    L += transition(theirs[ROUNDS[1]], theirs[ROUNDS[2]], "2025-04 → 2025-07（3 个月，原论文内部）")
    L += transition(theirs[ROUNDS[2]], ours, "2025-07 → 2026-08（13 个月，他们 → 我们）")
    L += transition(theirs[ROUNDS[0]], ours, "2024-11 → 2026-08（21 个月，他们 → 我们）")
    # 稳定性：三轮原论文数据里状态从未变化的站比例
    stable = sum(1 for s in panel if theirs[ROUNDS[0]][s] == theirs[ROUNDS[1]][s] == theirs[ROUNDS[2]][s])
    L += [f"- 原论文三轮内状态完全不变的面板站：{stable:,} / {len(panel):,} = {pct(stable, len(panel))}", ""]

    # ---- 3. 流失偏差：2026 失败率是否与早期 IPv6 状态相关 ----
    base = theirs[ROUNDS[0]]
    GONE = ("dead_domain", "no_address")      # 站点已消失（域名注销 / 注册但无地址记录）
    L += ["## 3. 流失偏差检验：2026 不可达率 vs 2024-11 状态", "",
          "gone = dead_domain + no_address（任何人都访问不到）；browser_only = 活着但浏览器测不到；",
          "各列为占该组**全部站**的比例，便于比较不同 IPv6 状态组的真实消失率。", "",
          "| 2024-11 状态 | n | 2026 失败率 | gone | server_down | browser_only | dns_error |",
          "|---|---|---|---|---|---|---|"]
    for lab in ["v4only", "partial", "full"]:
        grp = [s for s in sites if base.get(s) == lab]
        failed = [s for s in grp if ours.get(s, "fail") == "fail"]
        vc = Counter(verdicts.get(s, "") for s in failed)
        gone = vc["dead_domain"] + vc["no_address"]
        L.append(f"| {lab} | {len(grp):,} | {pct(len(failed), len(grp))} | "
                 f"{pct(gone, len(grp))} | {pct(vc['server_down'], len(grp))} | "
                 f"{pct(vc['browser_only_failure'], len(grp))} | {pct(vc['dns_error'], len(grp))} |")
    L.append("")

    # ---- 4. 死亡分类（判定阶梯）----
    failed_all = [s for s in sites if ours.get(s, "fail") == "fail"]
    L += [f"## 4. 2026 失败站解剖（{len(failed_all):,} 站）", ""]
    if verdicts:
        vc = Counter(verdicts.get(s, "unverified") for s in failed_all)
        L += ["| 判定 | 数量 | 占失败 | 占全体 |", "|---|---|---|---|"]
        for k, v in vc.most_common():
            L.append(f"| {k} | {v:,} | {pct(v, len(failed_all))} | {pct(v, len(sites))} |")
        # 曾在原论文任一轮成功、现在 dead_domain = 自然死亡
        alive_before = lambda s: any(theirs[rd].get(s) != "fail" for rd in ROUNDS)
        died = [s for s in failed_all if verdicts.get(s) == "dead_domain" and alive_before(s)]
        gone = [s for s in failed_all if verdicts.get(s) in GONE and alive_before(s)]
        alive = [s for s in failed_all if verdicts.get(s) == "browser_only_failure"]
        L += ["", f"- **自然死亡**（原论文期间曾存活 → 2026 权威 NXDOMAIN）：**{len(died):,}** 站"
              f"（{pct(len(died), len(sites))} of 100k）",
              f"- **站点消失**（曾存活 → dead_domain 或 no_address）：**{len(gone):,}** 站"
              f"（{pct(len(gone), len(sites))} of 100k）",
              f"- **活着但浏览器测不到**（browser_only_failure）：**{len(alive):,}** 站 = "
              f"{pct(len(alive), len(failed_all))} of 失败 → 名义损耗 {pct(len(failed_all), len(sites))} "
              f"中真正不可达的上限约 {pct(len(failed_all)-len(alive), len(sites))}"]
    else:
        L.append("（failure_verdicts.csv 尚未生成——运行 verify_failures.py 后重跑本脚本）")
    rc = Counter(ours_reason.get(s, "") for s in failed_all)
    L += ["", "浏览器失败原因：" + ", ".join(f"{k} {v:,}" for k, v in rc.most_common(6)), ""]

    (out_dir / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"\n-> {out_dir/'report.md'}")


if __name__ == "__main__":
    main()
