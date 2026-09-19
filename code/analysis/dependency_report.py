#!/usr/bin/env python3
"""依赖分类报告：谁在拖 IPv6 的后腿（复现原论文 §4.3 Fig. 9 + 分国家对照 + 可达性 × 类别）。

输入：measure.py 的 resources.csv、classify.py 的 site_classification.csv、
categorize_deps.py 的 dep_categories.csv。依赖集合规则与 classify.py 一致
（每主机取首行、排除重定向跳；只统计成功站）。

输出 results/dependencies/：
  report.md                     三张表 + 说明
  <run>_blockers_by_class.csv   表 1：partial 站的 IPv4-only 第三方阻塞者按类别
                                （主机×站对数 / 唯一主机数 / span≥100 站的重击主机数 / VT-only 口径）
  <run>_top_blockers.csv        各轮拖累最多的 50 个主机（host, drag, class, source）
  by_country.csv                表 2：多国家轮的分国家 A/B/C 口径与阻塞者类别构成
  <run>_reach_by_class.csv      表 3：全部第三方依赖按类别的 AAAA 率与 IPv6 可达率
用法：
  python code/analysis/dependency_report.py --run-dir data/raw/<run> [--run-dir ...] \\
      [--dep-categories data/processed/dep_categories.csv] [--out results/dependencies]
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

REPO_ROOT = Path(__file__).resolve().parents[2]
NONFUNCTIONAL = {"ads_tracking", "analytics"}
CLASS_ORDER = ["ads_tracking", "analytics", "social", "security", "cdn_hosting",
               "media_fonts", "search_portal", "other", "uncategorized"]
VT_SOURCES = {"vt_fqdn", "vt_etld1"}
HEAVY = 100          # 原论文只对 span ≥ 100 站的 IPv4-only 依赖域分类（findings C10）


def read_csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pct(a, b):
    return f"{a / b:.1%}" if b else "-"


def load_categories(p):
    return {r["host"]: (r["vt_class"], r["source"]) for r in read_csv(p)}


def dep_sets(res_path):
    """site -> (home_host, {host: 首行})；规则同 classify.py。"""
    by_site = defaultdict(list)
    with open(res_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            by_site[r["site"]].append(r)
    out = {}
    for site, rows in by_site.items():
        hosts = {}
        for r in rows:
            hosts.setdefault(r["resource_domain"], r)
        home = urlsplit(rows[0].get("final_url", "")).hostname or site
        for h in list(hosts):
            rr = hosts[h]
            if (h != home and rr["resource_type"] == "document"
                    and str(rr["http_status"]).startswith("3")):
                del hosts[h]
        out[site] = (home, hosts)
    return out


def new_country():
    return {"n_meas": 0, "a_full": 0, "b_full": 0, "b_full_upper": 0, "c_full": 0,
            "partial": 0, "ads_only_partial": 0, "pairs": Counter(), "hosts": Counter()}


def analyze_run(run_dir, cats):
    name = run_dir.name
    site_cls = {r["site"]: r
                for r in read_csv(REPO_ROOT / "data/processed" / name / "site_classification.csv")}
    deps = dep_sets(run_dir / "resources.csv")
    pair_cls, pair_cls_vt = Counter(), Counter()
    host_drag, host_cls = Counter(), {}
    per_country = defaultdict(new_country)
    reach = defaultdict(Counter)          # class -> pairs / aaaa / v6ok / v6bad
    n_meas = n_partial = 0
    for site, meta in site_cls.items():
        if meta["class_dns"] == "loading_failure":
            continue
        n_meas += 1
        _home, hosts = deps.get(site, (None, {}))
        pc = per_country[meta.get("country", "")]
        pc["n_meas"] += 1
        for r in hosts.values():                       # 表 3：全部第三方依赖
            if r["first_party"] != "no":
                continue
            c = cats.get(r["resource_domain"], ("uncategorized", "none"))[0]
            rc = reach[c]
            rc["pairs"] += 1
            if r["resource_AAAA"]:
                rc["aaaa"] += 1
                if r["resource_ipv6_reachable"] == "yes":
                    rc["v6ok"] += 1
                elif r["resource_ipv6_reachable"] == "no":
                    rc["v6bad"] += 1
        if meta["class_dns"] == "full":
            pc["a_full"] += 1
            pc["b_full"] += 1
            pc["b_full_upper"] += 1
        if meta["class_dns_fp"] == "full":
            pc["c_full"] += 1
        if meta["class_dns"] != "partial":
            continue
        n_partial += 1
        pc["partial"] += 1
        content, known = [], []
        for r in hosts.values():
            if r["resource_AAAA"]:
                continue
            if r["first_party"] == "yes":
                c, src = "first_party", ""
            else:
                c, src = cats.get(r["resource_domain"], ("uncategorized", "none"))
                pair_cls[c] += 1
                pair_cls_vt[c if src in VT_SOURCES else "uncategorized"] += 1
                host_drag[r["resource_domain"]] += 1
                host_cls[r["resource_domain"]] = (c, src)
                pc["pairs"][c] += 1
                pc["hosts"][r["resource_domain"]] += 1
            if c not in NONFUNCTIONAL:
                content.append(r)
                if c != "uncategorized":
                    known.append(r)
        if not content:
            pc["b_full"] += 1
            pc["ads_only_partial"] += 1
        if not known:
            pc["b_full_upper"] += 1
    return {"name": name, "n_meas": n_meas, "n_partial": n_partial,
            "pair_cls": pair_cls, "pair_cls_vt": pair_cls_vt,
            "host_drag": host_drag, "host_cls": host_cls,
            "per_country": per_country, "reach": reach}


def write_run_tables(res, out_dir, md):
    name = res["name"]
    pairs, pairs_vt = res["pair_cls"], res["pair_cls_vt"]
    tot = sum(pairs.values())
    uniq = Counter(c for c, _ in res["host_cls"].values())
    heavy = Counter(res["host_cls"][h][0] for h, d in res["host_drag"].items() if d >= HEAVY)
    n_heavy = sum(heavy.values())
    # 表 1
    with open(out_dir / f"{name}_blockers_by_class.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["class", "pairs", "pairs_share", "unique_hosts", "heavy_hosts_span_ge_100",
                    "pairs_vt_only", "pairs_vt_only_share"])
        for c in CLASS_ORDER:
            w.writerow([c, pairs[c], round(pairs[c] / tot, 4) if tot else "", uniq[c], heavy[c],
                        pairs_vt[c], round(pairs_vt[c] / tot, 4) if tot else ""])
    md.append(f"### {name}\n")
    md.append(f"成功站 {res['n_meas']:,}，partial {res['n_partial']:,}；partial 站的 IPv4-only 第三方阻塞对 "
              f"{tot:,}（唯一主机 {len(res['host_drag']):,}，其中 span ≥ {HEAVY} 站的重击主机 {n_heavy:,}）。\n")
    md.append("| 类别 | 阻塞对 | 占比 | 唯一主机 | 重击主机(≥100站) | VT-only 口径占比 |")
    md.append("|---|---|---|---|---|---|")
    for c in CLASS_ORDER:
        md.append(f"| {c} | {pairs[c]:,} | {pct(pairs[c], tot)} | {uniq[c]:,} | {heavy[c]:,} | "
                  f"{pct(pairs_vt[c], tot)} |")
    md.append("")
    # top blockers
    top = sorted(res["host_drag"].items(), key=lambda kv: (-kv[1], kv[0]))[:50]
    with open(out_dir / f"{name}_top_blockers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["host", "drag_sites", "class", "source"])
        for h, d in top:
            w.writerow([h, d, *res["host_cls"][h]])
    md.append("拖累最多的 15 个主机（drag = 出现在多少个 partial 站的阻塞者里）：\n")
    md.append("| 主机 | drag | 类别 | 来源 |")
    md.append("|---|---|---|---|")
    for h, d in top[:15]:
        c, src = res["host_cls"][h]
        md.append(f"| {h} | {d:,} | {c} | {src} |")
    md.append("")
    # 表 3
    reach = res["reach"]
    with open(out_dir / f"{name}_reach_by_class.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["class", "pairs", "aaaa_rate", "v6_reachable", "v6_unreachable", "unreachable_share"])
        for c in CLASS_ORDER:
            rc = reach[c]
            w.writerow([c, rc["pairs"], round(rc["aaaa"] / rc["pairs"], 4) if rc["pairs"] else "",
                        rc["v6ok"], rc["v6bad"],
                        round(rc["v6bad"] / (rc["v6ok"] + rc["v6bad"]), 4) if rc["v6ok"] + rc["v6bad"] else ""])
    return reach


def write_reach_table(runs, md):
    md.append("| 类别 | " + " | ".join(f"{r['name'].split('_', 1)[1]} AAAA率 / 不可达" for r in runs) + " |")
    md.append("|---|" + "---|" * len(runs))
    for c in CLASS_ORDER:
        cells = []
        for r in runs:
            rc = r["reach"][c]
            probed = rc["v6ok"] + rc["v6bad"]
            cells.append(f"{pct(rc['aaaa'], rc['pairs'])} / {pct(rc['v6bad'], probed)} (n={rc['pairs']:,})")
        md.append(f"| {c} | " + " | ".join(cells) + " |")
    md.append("")


def write_country_table(res, out_dir, md):
    pcs = {c: v for c, v in res["per_country"].items() if c}
    if len(pcs) < 2:
        return
    rows = []
    md.append(f"### {res['name']}\n")
    md.append("| 国家 | 成功站 | A-full(论文) | B-full(内容,下界) | B-full 上界 | C-full(第一方) | partial | 只被广告拖(占partial) | "
              "阻塞对: ads | uncat | cdn | security | other | 拖累前 3 主机 |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c, pc in sorted(pcs.items(), key=lambda kv: -kv[1]["n_meas"]):
        n, pr = pc["n_meas"], sum(pc["pairs"].values())
        top3 = ", ".join(f"{h} ({d:,})" for h, d in pc["hosts"].most_common(3))
        other_share = sum(v for k, v in pc["pairs"].items()
                          if k not in ("ads_tracking", "uncategorized", "cdn_hosting", "security"))
        md.append(f"| {c} | {n:,} | {pct(pc['a_full'], n)} | {pct(pc['b_full'], n)} | {pct(pc['b_full_upper'], n)} | "
                  f"{pct(pc['c_full'], n)} | {pct(pc['partial'], n)} | {pct(pc['ads_only_partial'], pc['partial'])} | "
                  f"{pct(pc['pairs']['ads_tracking'], pr)} | {pct(pc['pairs']['uncategorized'], pr)} | "
                  f"{pct(pc['pairs']['cdn_hosting'], pr)} | {pct(pc['pairs']['security'], pr)} | "
                  f"{pct(other_share, pr)} | {top3} |")
        rows.append({"run": res["name"], "country": c, "n_measured": n, "a_full": pc["a_full"],
                     "b_full": pc["b_full"], "b_full_upper": pc["b_full_upper"], "c_full": pc["c_full"],
                     "partial": pc["partial"], "ads_only_partial": pc["ads_only_partial"],
                     **{f"pairs_{k}": pc["pairs"][k] for k in CLASS_ORDER},
                     "top_blockers": "; ".join(f"{h}:{d}" for h, d in pc["hosts"].most_common(10))})
    md.append("")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", action="append", required=True)
    ap.add_argument("--dep-categories", default=str(REPO_ROOT / "data/processed/dep_categories.csv"))
    ap.add_argument("--out", default=str(REPO_ROOT / "results/dependencies"))
    args = ap.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    cats = load_categories(args.dep_categories)
    runs = [analyze_run(Path(d), cats) for d in args.run_dir]

    md = ["# 依赖分类报告：谁在拖 IPv6 的后腿\n",
          f"分类表：`{Path(args.dep_categories).relative_to(REPO_ROOT) if str(args.dep_categories).startswith(str(REPO_ROOT)) else args.dep_categories}`"
          "（VT 具体类 > CURATED > EasyList > 主机名 token > VT other > uncategorized；"
          "VT-only 口径 = 只认 vt_fqdn/vt_etld1 来源，其余记 uncategorized，用于对齐原论文只用 VirusTotal 的做法）。"
          "依赖集合与 classify.py 一致：首页+5内链、每主机取首行、排除重定向跳；只统计成功站。\n",
          "## 1. partial 站的 IPv4-only 第三方阻塞者按类别（复现原论文 §4.3 Fig. 9）\n",
          f"原论文只对 span ≥ {HEAVY} 站的 396 个重击域分类（ads ≈175、IT ≈70、trackers/CDN/analytics 各 ≈25，findings C10）；"
          "本表对全部阻塞者分类，并单列重击主机数便于对照。\n"]
    country_rows = []
    for r in runs:
        write_run_tables(r, out_dir, md)
    md.append("## 2. 分国家对照（10 国轮；三层口径 + 阻塞者构成 + 本土拖累主机）\n")
    md.append("B-full 下界 = uncategorized 阻塞者按内容算；上界 = 也剔除 uncategorized。"
              "「只被广告拖」= partial 站的阻塞者全是 ads_tracking/analytics（B 口径下升为 full）。\n")
    for r in runs:
        rows = write_country_table(r, out_dir, md)
        if rows:
            country_rows.extend(rows)
    if country_rows:
        with open(out_dir / "by_country.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(country_rows[0].keys()))
            w.writeheader()
            w.writerows(country_rows)
    md.append("## 3. 可达性 × 类别：全部第三方依赖（不限 partial 站）的 AAAA 率与 IPv6 TLS 不可达率\n")
    md.append("单元格 = AAAA 率 / 有 AAAA 者中实测不可达占比（n = 主机×站对）。\n")
    write_reach_table(runs, md)
    (out_dir / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"-> {out_dir / 'report.md'}")


if __name__ == "__main__":
    main()
