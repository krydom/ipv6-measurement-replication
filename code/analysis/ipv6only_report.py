#!/usr/bin/env python3
"""IPv6-only 客户端实验报告：同一批站，双栈 vantage vs IPv6-only vantage（IPv4 被阻断）背靠背加载。

回答原论文停在 DNS 层的问题：partial 到底"坏不坏"。
- 主文档能否加载（ipv4_only 对照组应全失败；apex 有 A 无 AAAA 的站 = "apex 陷阱"应失败）；
- partial 站在 IPv6-only 下哪些资源实际失败（load_error），与双栈轮预测的阻塞者（无 AAAA 主机）对比；
- 功能性/装饰性判定的预测力：失败资源里 script/css/xhr/document 的占比、可见文本量比值。

输入：--dual <run-dir>（双栈轮，需先 classify.py --dep-categories 生成 site_classification.csv）
      --v6only <run-dir>（IPv6-only 轮原始输出）
输出：results/ipv6only/<v6only run>/report.md + CSV
"""
import argparse
import csv
import statistics
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
COUNTRIES = ["Japan", "China", "Korea", "USA", "Germany", "India", "France", "Italy", "UK", "Russia"]
FUNCTIONAL = {"document", "script", "stylesheet", "xhr", "fetch", "websocket", "manifest", "eventsource"}


def read_csv(p):
    p = Path(p)
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pct(a, b):
    return f"{a / b:.1%}" if b else "-"


def by_site(res_path):
    d = defaultdict(dict)
    for r in read_csv(res_path):
        d[r["site"]].setdefault(r["resource_domain"], r)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dual", required=True)
    ap.add_argument("--v6only", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    dual, v6 = Path(args.dual), Path(args.v6only)
    out = Path(args.out) if args.out else REPO_ROOT / "results/ipv6only" / v6.name
    out.mkdir(parents=True, exist_ok=True)
    cls = {r["site"]: r for r in read_csv(REPO_ROOT / "data/processed" / dual.name / "site_classification.csv")}
    d_res, v_res = by_site(dual / "resources.csv"), by_site(v6 / "resources.csv")
    v_fail = {r["site"]: r for r in read_csv(v6 / "failures.csv")}
    d_fail = {r["site"]: r for r in read_csv(dual / "failures.csv")}
    sites = [s for s in cls if cls[s]["class_dns"] != "loading_failure" and (s in v_res or s in v_fail)]

    rows = []
    for s in sites:
        m = cls[s]
        dh, vh = d_res.get(s, {}), v_res.get(s, {})
        loaded = s in vh and bool(vh)
        vf = v_fail.get(s, {})
        pred_block = {h for h, r in dh.items() if not r["resource_AAAA"]}
        failed = {h for h, r in vh.items() if r.get("load_error")}
        failed_fn = {h for h in failed if vh[h]["resource_type"] in FUNCTIONAL}
        # 双栈轮出现、IPv6-only 轮根本没请求到的主机（被前置失败连带）
        d_text = next((r.get("page_text_len") for r in dh.values()), "")
        v_text = next((r.get("page_text_len") for r in vh.values()), "")
        try:
            ratio = (int(v_text) / int(d_text)) if d_text and v_text and int(d_text) > 0 else ""
        except ValueError:
            ratio = ""
        tp = len(failed & pred_block)
        rows.append({"site": s, "country": m["country"], "class_dns": m["class_dns"], "partial_kind": m["partial_kind"],
                     "apex_AAAA": m["initial_AAAA"], "home_AAAA": m["home_AAAA"],
                     "v6only_loaded": "yes" if loaded else "no", "v6only_failure_reason": vf.get("failure_reason", ""),
                     "v6only_main_status": next((r["main_status"] for r in vh.values()), ""),
                     "n_hosts_dual": len(dh), "n_hosts_v6only": len(vh), "n_pred_blockers": len(pred_block),
                     "n_failed": len(failed), "n_failed_functional": len(failed_fn),
                     "failed_hosts": ";".join(sorted(failed))[:2000],
                     "pred_hit": tp, "text_ratio": f"{ratio:.3f}" if ratio != "" else ""})
    with open(out / "site_ipv6only.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    md = [f"# IPv6-only 客户端实验 — {v6.name} vs {dual.name}", "",
          f"样本 {len(rows):,} 站（双栈轮成功站）。IPv6-only = 同一 VPS、进程级 IPv4 出口 REJECT（net-unreachable），"
          "DNS 经本机 stub（可解析 A），协议同双栈轮（首页+5内链、www 回退）。", ""]
    # 1 主文档
    md += ["## 1. 主文档在 IPv6-only 下能否加载（按双栈分类）", "",
           "| 双栈分类 | 站数 | IPv6-only 加载成功 | 失败原因 top-3 |", "|---|---|---|---|"]
    for k in ["full", "partial", "ipv4_only"]:
        sub = [r for r in rows if r["class_dns"] == k]
        ok = sum(1 for r in sub if r["v6only_loaded"] == "yes")
        fr = Counter(r["v6only_failure_reason"] for r in sub if r["v6only_loaded"] == "no").most_common(3)
        md.append(f"| {k} | {len(sub):,} | {pct(ok, len(sub))} | " + ", ".join(f"{a} {b}" for a, b in fr) + " |")
    md += ["", "**apex 陷阱**（双栈 full/partial 但 apex 无 AAAA：IPv6-only 用户敲裸域名）：", "",
           "| apex AAAA | 站数 | 加载成功 |", "|---|---|---|"]
    for k in ["yes", "no"]:
        sub = [r for r in rows if r["class_dns"] in ("full", "partial") and r["apex_AAAA"] == k]
        md.append(f"| {k} | {len(sub):,} | {pct(sum(1 for r in sub if r['v6only_loaded'] == 'yes'), len(sub))} |")
    md.append("")
    # 2 资源级
    md += ["## 2. 加载成功的站里资源实际失败情况（按双栈分类 / partial 严重度）", "",
           "| 组 | 站数 | ≥1 资源失败 | ≥1 功能性资源失败 | 失败资源数中位 | 预测阻塞者命中率(失败∩预测/失败) | 预测覆盖率(失败∩预测/预测) | 文本量比值中位 | 文本量<50% |",
           "|---|---|---|---|---|---|---|---|---|"]
    groups = [("full", lambda r: r["class_dns"] == "full"), ("partial", lambda r: r["class_dns"] == "partial"),
              ("partial/functional", lambda r: r["partial_kind"] == "functional"),
              ("partial/decorative", lambda r: r["partial_kind"] == "decorative"),
              ("partial/unknown", lambda r: r["partial_kind"] == "unknown")]
    grows = []
    for gname, fn in groups:
        sub = [r for r in rows if fn(r) and r["v6only_loaded"] == "yes"]
        if not sub:
            continue
        anyf = sum(1 for r in sub if r["n_failed"] > 0)
        anyfn = sum(1 for r in sub if r["n_failed_functional"] > 0)
        medf = statistics.median(r["n_failed"] for r in sub)
        tf, tp, tpred = sum(r["n_failed"] for r in sub), sum(r["pred_hit"] for r in sub), sum(r["n_pred_blockers"] for r in sub)
        ratios = [float(r["text_ratio"]) for r in sub if r["text_ratio"]]
        medr = statistics.median(ratios) if ratios else ""
        low = sum(1 for x in ratios if x < 0.5)
        md.append(f"| {gname} | {len(sub):,} | {pct(anyf, len(sub))} | {pct(anyfn, len(sub))} | {medf:.0f} | {pct(tp, tf)} | {pct(tp, tpred)} | "
                  f"{medr if medr == '' else f'{medr:.2f}'} | {pct(low, len(ratios))} |")
        grows.append([gname, len(sub), anyf, anyfn, medf, tf, tp, tpred, medr, low, len(ratios)])
    with open(out / "groups.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["group", "sites", "any_failed", "any_functional_failed", "median_failed", "failed_total",
                                  "pred_hit", "pred_total", "median_text_ratio", "text_ratio_lt_50", "n_ratio"]] + grows)
    md.append("")
    # 3 失败最多的主机
    fh = Counter()
    for r in rows:
        for h in r["failed_hosts"].split(";"):
            if h:
                fh[h] += 1
    md += ["## 3. IPv6-only 下实际失败最多的主机", "", "| 主机 | 失败站数 |", "|---|---|"] + \
          [f"| {h} | {v:,} |" for h, v in fh.most_common(20)] + [""]
    # 4 分国家
    md += ["## 4. 分国家：主文档加载率（AAAA 站）与 partial 站功能性失败率", "",
           "| 国家 | AAAA 站 | 加载成功 | partial 站 | ≥1 功能性失败 | 文本量<50% |", "|---|---|---|---|---|---|"]
    for c in COUNTRIES:
        sub = [r for r in rows if r["country"] == c and r["home_AAAA"] == "yes"]
        if not sub:
            continue
        ok = sum(1 for r in sub if r["v6only_loaded"] == "yes")
        ps = [r for r in sub if r["class_dns"] == "partial" and r["v6only_loaded"] == "yes"]
        ratios = [float(r["text_ratio"]) for r in ps if r["text_ratio"]]
        md.append(f"| {c} | {len(sub):,} | {pct(ok, len(sub))} | {len(ps):,} | "
                  f"{pct(sum(1 for r in ps if r['n_failed_functional'] > 0), len(ps))} | {pct(sum(1 for x in ratios if x < 0.5), len(ratios))} |")
    md.append("")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"-> {out / 'report.md'}")


if __name__ == "__main__":
    main()
