#!/usr/bin/env python3
"""DNS 解析链 IPv6 就绪度报告（dns_chain.py 输出 × 站点分类）。

回答：站点/依赖"有 AAAA"之外，IPv6-only 客户端能否把它们**解析**出来（每个 zone 至少一台 NS 有 AAAA），
以及同一批域名的邮件层（MX）IPv6 状态 → 三层就绪度：Web(AAAA) / DNS 链 / 邮件。

输入：data/processed/<run>/site_classification.csv、data/raw/<run>/resources.csv、
      dns_chain.py 的 <chain>.csv 与 <chain>_mx.csv
输出：results/dns_readiness/<run>/report.md + CSV
用法：
  python code/analysis/dns_readiness_report.py --run-dir data/raw/<run> --chain data/processed/dns_chain_10x10000.csv
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import tldextract

REPO_ROOT = Path(__file__).resolve().parents[2]
_ex = tldextract.TLDExtract(suffix_list_urls=())
COUNTRIES = ["Japan", "China", "Korea", "USA", "Germany", "India", "France", "Italy", "UK", "Russia"]


def read_csv(p):
    p = Path(p)
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pct(a, b):
    return f"{a / b:.1%}" if b else "-"


def etld1(h):
    return _ex(h).top_domain_under_public_suffix or h


def dep_sets(res_path, cls):
    by_site = defaultdict(dict)
    with open(res_path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s = r["site"]
            if s in cls and cls[s]["class_dns"] != "loading_failure":
                by_site[s].setdefault(r["resource_domain"], r)
    out = {}
    for s, hosts in by_site.items():
        home = cls[s]["home_host"]
        keep = {}
        for h, r in hosts.items():
            if h != home and r["resource_type"] == "document" and str(r["http_status"]).startswith("3"):
                continue
            keep[h] = r
        out[s] = keep
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--chain", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    run = Path(args.run_dir)
    name = run.name
    out = Path(args.out) if args.out else REPO_ROOT / "results/dns_readiness" / name
    out.mkdir(parents=True, exist_ok=True)
    cls = {r["site"]: r for r in read_csv(REPO_ROOT / "data/processed" / name / "site_classification.csv")}
    chain = {r["host"]: r for r in read_csv(args.chain)}
    mx = {r["etld1"]: r for r in read_csv(Path(args.chain).with_name(Path(args.chain).stem + "_mx.csv"))}
    deps = dep_sets(run / "resources.csv", cls)
    meas = [r for r in cls.values() if r["class_dns"] != "loading_failure"]
    countries = [c for c in COUNTRIES if any(r["country"] == c for r in meas)] or sorted({r["country"] for r in meas})

    def resolvable(h):
        rec = chain.get(h)
        return rec["v6_resolvable"] if rec else "missing"

    # 站点级
    site_rows = []
    for r in meas:
        s = r["site"]
        hosts = deps.get(s, {})
        home_ok = resolvable(r["home_host"])
        apex_ok = resolvable(s)
        dep_status = Counter(resolvable(h) for h in hosts)
        # AAAA 依赖里不可解析的（"DNS 层的 partial"）
        aaaa_hosts = [h for h, rr in hosts.items() if rr["resource_AAAA"]]
        aaaa_unres = [h for h in aaaa_hosts if resolvable(h) == "no"]
        v6only_class = r["class_dns"]
        if r["class_dns"] in ("full", "partial") and home_ok == "no":
            v6only_class = "unresolvable_home"
        elif r["class_dns"] == "full" and aaaa_unres:
            v6only_class = "partial_dns"
        m = mx.get(etld1(s), {})
        site_rows.append({"site": s, "country": r["country"], "class_dns": r["class_dns"], "home_AAAA": r["home_AAAA"],
                          "home_host": r["home_host"], "home_v6_resolvable": home_ok, "apex_v6_resolvable": apex_ok,
                          "home_blocking_zone": (chain.get(r["home_host"]) or {}).get("blocking_zone", ""),
                          "n_deps": len(hosts), "n_deps_unresolvable": dep_status["no"],
                          "n_aaaa_deps_unresolvable": len(aaaa_unres), "class_v6only_dns": v6only_class,
                          "mx_v6": m.get("mx_v6", "missing"), "n_mx": m.get("n_mx", ""), "flags": r["flags"]})
    with open(out / "site_dns_readiness.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(site_rows[0].keys()))
        w.writeheader()
        w.writerows(site_rows)

    md = [f"# DNS 解析链 IPv6 就绪度 — {name}", "",
          f"链数据：`{args.chain}`（{len(chain):,} 主机；zone 顶点 = 注册域起向下逐级 NS 探测；zone 就绪 = ≥1 台 NS 有 AAAA；"
          "未检查父 zone 的 AAAA glue → 结果为上界）。分母 = 成功站。", ""]
    # 1 三层就绪度
    md += ["## 1. 三层就绪度：Web（首页 AAAA）/ DNS 链（首页主机 IPv6 可解析）/ 邮件（MX 有 AAAA）", "",
           "| 国家 | 成功站 | 首页 AAAA | 其中 DNS 链不可解析 | apex 不可解析（全体） | full 站 | full 但依赖不可解析 | 有 MX 的站 | MX 有 AAAA |",
           "|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for c in countries + ["ALL"]:
        sub = site_rows if c == "ALL" else [r for r in site_rows if r["country"] == c]
        n = len(sub)
        aaaa = [r for r in sub if r["home_AAAA"] == "yes"]
        a_unres = sum(1 for r in aaaa if r["home_v6_resolvable"] == "no")
        apex_unres = sum(1 for r in sub if r["apex_v6_resolvable"] == "no")
        full = [r for r in sub if r["class_dns"] == "full"]
        full_dep = sum(1 for r in full if r["class_v6only_dns"] in ("partial_dns", "unresolvable_home"))
        has_mx = [r for r in sub if r["mx_v6"] in ("yes", "no")]
        mx6 = sum(1 for r in has_mx if r["mx_v6"] == "yes")
        md.append(f"| {c} | {n:,} | {pct(len(aaaa), n)} | {pct(a_unres, len(aaaa))} | {pct(apex_unres, n)} | {pct(len(full), n)} | "
                  f"{pct(full_dep, len(full))} | {pct(len(has_mx), n)} | {pct(mx6, len(has_mx))} |")
        rows.append([c, n, len(aaaa), a_unres, apex_unres, len(full), full_dep, len(has_mx), mx6])
    with open(out / "three_layer_by_country.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["country", "measured", "home_aaaa", "home_aaaa_unresolvable", "apex_unresolvable",
                                  "full", "full_deps_unresolvable", "has_mx", "mx_aaaa"]] + rows)
    md.append("")
    # 2 阻塞 zone / NS 提供商
    md += ["## 2. 谁的 DNS 没上 IPv6：阻塞 zone（按受影响的 首页主机 / 依赖主机 计）", ""]
    home_block = Counter(r["home_blocking_zone"] for r in site_rows if r["home_v6_resolvable"] == "no")
    dep_block = Counter()
    for s, hosts in deps.items():
        for h in hosts:
            rec = chain.get(h)
            if rec and rec["v6_resolvable"] == "no":
                dep_block[rec["blocking_zone"]] += 1
    # NS 提供商：阻塞 zone 里没有 AAAA 的 NS 的注册域（<chain>_blocking_ns.csv，dns_chain.py --blocking-ns），
    # 按受影响主机数计；文件缺失时退化为阻塞 zone 自身
    bns = {r["zone"]: r for r in read_csv(Path(args.chain).with_name(Path(args.chain).stem + "_blocking_ns.csv"))}
    ns_provider = Counter()
    for h, rec in chain.items():
        if rec["v6_resolvable"] == "no" and rec["blocking_zone"]:
            b = bns.get(rec["blocking_zone"])
            provs = {etld1(n) for n in b["ns_without_aaaa"].split(";") if n} if b and b["ns_without_aaaa"] else {rec["blocking_zone"]}
            for pv in provs:
                ns_provider[pv] += 1
    md += ["| 阻塞 zone（首页） | 站数 |", "|---|---|"] + [f"| {z} | {v:,} |" for z, v in home_block.most_common(15)] + [""]
    md += ["| 阻塞 zone（依赖，主机×站对） | 对数 |", "|---|---|"] + [f"| {z} | {v:,} |" for z, v in dep_block.most_common(15)] + [""]
    md += ["NS 提供商（阻塞 zone 里**没有 AAAA 的 NS** 的注册域，按受影响主机计；含第三方依赖主机）：", "",
           "| NS 提供商（无 AAAA） | 不可解析主机数 |", "|---|---|"] + [f"| {z} | {v:,} |" for z, v in ns_provider.most_common(15)] + [""]
    with open(out / "blocking_zones.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scope", "zone", "count"])
        for z, v in home_block.most_common(200):
            w.writerow(["home", z, v])
        for z, v in dep_block.most_common(500):
            w.writerow(["dependency", z, v])
    # 3 覆盖情况
    st = Counter(r["v6_resolvable"] for r in chain.values())
    md += ["## 3. 链数据覆盖", "", f"主机判定分布：{dict(st)}；本轮依赖主机在链数据中缺失："
           f"{sum(1 for hosts in deps.values() for h in hosts if h not in chain):,} 对。", ""]
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"-> {out / 'report.md'}")


if __name__ == "__main__":
    main()
