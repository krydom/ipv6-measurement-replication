#!/usr/bin/env python3
"""站点级 IPv6 支持分类：原论文 DNS 口径 + 本研究的连通性(reachability)口径。

输入 measure.py 的输出目录（data/raw/...），输出：
  data/processed/<run名>/site_classification.csv   每站一行
  results/<run名>/summary_by_country.csv           每国汇总
用法：
  python code/analysis/classify.py --run-dir data/raw/2026-08-27_jp-conoha_sites_pilot_200 \\
      [--targets <sites.csv>]      # 提供时联结 flags/crux_country_bucket/list_source

分类定义（与 CLAUDE.md §2 对齐）：
  「首页」= 重定向后的落地主机（final_url 的 host，= 原论文 root_fqdn 语义；
  apex 无 AAAA 但 www. 有的站占 ~9%，按 apex 判会把首页 AAAA 率压低 7pp）。
  「资源域名」= 页面加载的全部主机，**不含**重定向跳（3xx document 的主机），与原论文
  site_dependencies 一致（其含 apex 跳的站仅 4.5%）。apex 的 A/AAAA 仍保留在 initial_* 列。
  class_dns   —— 原论文口径（只看 AAAA 是否存在）：
    loading_failure  首页未加载成功（无任何资源记录）
    ipv4_only        首页无 AAAA（= 原论文 unavailable）
    full             首页有 AAAA 且全部资源域名都有 AAAA
    partial          首页有 AAAA 但存在无 AAAA 的资源域名
  class_reach —— 本研究口径（AAAA 存在且 IPv6 TLS 实测可达才算数）：
    同上四类；vantage 无 IPv6 时输出 no_v6_vantage；http 入口站（http-only）输出 n/a_http
    （探测是 TLS:443，对其不适用，也不计入 aaaa_but_unreachable）
  aaaa_but_unreachable —— 首页有 AAAA 但 IPv6 TLS 连不通（新维度，站点级）
  class_dns_fp / class_reach_fp —— **运营者口径**：只看第一方资源（同 eTLD+1）；
    与 class_dns 的差 = 纯被第三方（广告/追踪/CDN）拖累的站。三层口径见 findings A9。
  class_dns_content / class_dns_content_upper —— **内容口径 B**（需 --dep-categories）：
    阻塞者中剔除 ads_tracking/analytics 类后再判 full/partial；uncategorized 阻塞者按内容算
    （= 下界），_upper 把 uncategorized 也剔除（= 上界）。无分类表时两者都等于 class_dns。
  load_incomplete —— 首页有部分资源但加载过程报错（计入已测量，单列标记）
  partial_kind —— partial 的严重程度 = 资源类型 × 依赖分类（--dep-categories 提供
    host→class 表时启用联合判定；否则只按资源类型，会把广告脚本也算功能性）：
    functional   至少一个无 AAAA 主机提供 document/script/stylesheet/xhr/fetch/websocket/manifest
                 且其分类不是 ads_tracking/analytics（IPv6-only 客户端下页面功能会坏）
    decorative   阻塞主机全是 ads/analytics，或只提供 image/ping/beacon/font/media 等
    unknown      功能类型的阻塞者全部 uncategorized（分类补全后可归位）
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

REPO_ROOT = Path(__file__).resolve().parents[2]

OUT_COLUMNS = [
    "site", "country", "in_country_pos", "vantage",
    "class_dns", "class_reach", "class_dns_fp", "class_reach_fp",
    "class_dns_content", "class_dns_content_upper", "n_blockers_content",
    "partial_kind", "n_blockers", "n_blockers_functional",
    "aaaa_but_unreachable", "load_incomplete",
    "home_host", "home_AAAA", "home_ipv6_reachable",
    "initial_AAAA", "initial_ipv6_reachable", "main_status", "final_url",
    "n_hosts", "n_hosts_aaaa", "n_hosts_v6ok", "n_hosts_aaaa_unreachable",
    "n_first_party", "failure_reason",
    "crux_country_bucket", "flags", "list_source", "classification_method",
]


def read_csv(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


DEP_CATEGORIES = {}          # host -> class（由 --dep-categories 装载）
NONFUNCTIONAL_CLASSES = {"ads_tracking", "analytics"}


def classify_site(res_rows, failure_row):
    """res_rows: 该站的资源行；failure_row: 失败行（可为 None）。返回输出行 dict。"""
    if not res_rows:
        return {"class_dns": "loading_failure", "class_reach": "loading_failure",
                "class_dns_fp": "loading_failure", "class_reach_fp": "loading_failure",
                "class_dns_content": "loading_failure", "class_dns_content_upper": "loading_failure",
                "n_blockers_content": 0,
                "partial_kind": "", "n_blockers": 0, "n_blockers_functional": 0,
                "aaaa_but_unreachable": "", "load_incomplete": "",
                "home_host": "", "home_AAAA": "", "home_ipv6_reachable": "",
                "initial_AAAA": "", "initial_ipv6_reachable": "",
                "main_status": "", "final_url": "",
                "n_hosts": 0, "n_hosts_aaaa": 0, "n_hosts_v6ok": 0,
                "n_hosts_aaaa_unreachable": 0, "n_first_party": 0,
                "failure_reason": (failure_row or {}).get("failure_reason", "")}

    r0 = res_rows[0]
    apex_aaaa = bool(r0["initial_AAAA"])
    apex_reach = r0["initial_ipv6_reachable"]
    degraded = apex_reach == "no_v6_vantage" or any(
        r["resource_ipv6_reachable"] == "no_v6_vantage" for r in res_rows)

    hosts = {}
    for r in res_rows:
        h = r["resource_domain"]
        if h not in hosts:
            hosts[h] = r

    # 首页 = 落地主机（final_url 的 host）；找不到其资源行时回退到 apex
    home_host = urlsplit(r0.get("final_url", "")).hostname or r0["site"]
    home_row = hosts.get(home_host)
    if home_row is not None:
        init_aaaa = bool(home_row["resource_AAAA"])
        init_reach = home_row["resource_ipv6_reachable"]
    else:
        home_host, init_aaaa, init_reach = r0["site"], apex_aaaa, apex_reach

    # 依赖集合排除重定向跳：非落地主机且其代表行是 3xx 的 document
    for h in list(hosts):
        rr = hosts[h]
        if (h != home_host and rr["resource_type"] == "document"
                and str(rr["http_status"]).startswith("3")):
            del hosts[h]
    if home_row is not None:
        hosts.setdefault(home_host, home_row)
    n_hosts = len(hosts)
    n_aaaa = sum(1 for r in hosts.values() if r["resource_AAAA"])
    n_v6ok = sum(1 for r in hosts.values() if r["resource_ipv6_reachable"] == "yes")
    n_aaaa_unreach = sum(1 for r in hosts.values()
                         if r["resource_AAAA"] and r["resource_ipv6_reachable"] == "no")

    # DNS 口径
    if not init_aaaa:
        class_dns = "ipv4_only"
    elif n_aaaa == n_hosts:
        class_dns = "full"
    else:
        class_dns = "partial"

    # reachability 口径：host 的 IPv6「可用」= 有 AAAA 且实测 yes
    # http 入口站（首页最终 URL 为 http://）：IPv6 探测是 TLS:443，对 http-only 站必然失败，
    # 不能判为"不可达"→ reach 口径标 n/a_http，且不计入 aaaa_but_unreachable
    http_entry = r0.get("final_url", "").startswith("http://")
    if http_entry:
        class_reach = "n/a_http"
    elif degraded:
        class_reach = "no_v6_vantage"
    elif not (init_aaaa and init_reach == "yes"):
        class_reach = "ipv4_only"
    elif n_v6ok == n_hosts:
        class_reach = "full"
    else:
        class_reach = "partial"

    # partial 严重程度：阻塞主机（无 AAAA）按其资源类型分功能性/装饰性
    FUNCTIONAL_TYPES = {"document", "script", "stylesheet", "xhr", "fetch",
                        "websocket", "manifest", "eventsource"}
    blockers = [r for r in hosts.values() if not r["resource_AAAA"]]
    fn_blockers = [r for r in blockers if r["resource_type"] in FUNCTIONAL_TYPES]
    def cat(r):
        return DEP_CATEGORIES.get(r["resource_domain"], "uncategorized") \
            if r["first_party"] == "no" else "first_party"
    if DEP_CATEGORIES:
        fn_known = [r for r in fn_blockers
                    if cat(r) not in NONFUNCTIONAL_CLASSES and cat(r) != "uncategorized"]
        fn_unknown = [r for r in fn_blockers if cat(r) == "uncategorized"]
    else:
        fn_known, fn_unknown = fn_blockers, []
    # 内容口径 B：阻塞者中剔除 ads_tracking/analytics（第一方与其余类别都算内容）；
    # uncategorized 按内容算 = 下界，再把 uncategorized 也剔除 = 上界
    content_blockers = [r for r in blockers if cat(r) not in NONFUNCTIONAL_CLASSES]
    content_known = [r for r in content_blockers if cat(r) != "uncategorized"]
    if not init_aaaa:
        class_dns_content = class_dns_content_upper = "ipv4_only"
    else:
        class_dns_content = "full" if not content_blockers else "partial"
        class_dns_content_upper = ("full" if not content_known else "partial") \
            if DEP_CATEGORIES else class_dns_content
    n_block_fn = len(fn_known)
    if class_dns != "partial":
        partial_kind = ""
    elif fn_known:
        partial_kind = "functional"
    elif fn_unknown:
        partial_kind = "unknown"
    else:
        partial_kind = "decorative"

    # 运营者口径（仅第一方资源）
    fp = [r for r in hosts.values() if r["first_party"] == "yes"]
    fp_aaaa_all = all(r["resource_AAAA"] for r in fp)
    fp_v6ok_all = all(r["resource_ipv6_reachable"] == "yes" for r in fp)
    class_dns_fp = ("ipv4_only" if not init_aaaa else
                    "full" if fp_aaaa_all else "partial")
    class_reach_fp = ("n/a_http" if http_entry else
                      "no_v6_vantage" if degraded else
                      "ipv4_only" if not (init_aaaa and init_reach == "yes") else
                      "full" if fp_v6ok_all else "partial")

    return {"class_dns": class_dns, "class_reach": class_reach,
            "class_dns_fp": class_dns_fp, "class_reach_fp": class_reach_fp,
            "class_dns_content": class_dns_content,
            "class_dns_content_upper": class_dns_content_upper,
            "n_blockers_content": len(content_blockers),
            "partial_kind": partial_kind, "n_blockers": len(blockers),
            "n_blockers_functional": n_block_fn,
            "aaaa_but_unreachable":
                "" if http_entry else
                "yes" if (init_aaaa and init_reach == "no") else
                ("" if not init_aaaa or degraded else "no"),
            "load_incomplete": "yes" if failure_row else "",
            "home_host": home_host,
            "home_AAAA": "yes" if init_aaaa else "no",
            "home_ipv6_reachable": init_reach,
            "initial_AAAA": "yes" if apex_aaaa else "no",
            "initial_ipv6_reachable": apex_reach,
            "main_status": r0.get("main_status", ""),
            "final_url": r0.get("final_url", ""),
            "n_hosts": n_hosts, "n_hosts_aaaa": n_aaaa, "n_hosts_v6ok": n_v6ok,
            "n_hosts_aaaa_unreachable": n_aaaa_unreach,
            "n_first_party": sum(1 for r in hosts.values()
                                 if r["first_party"] == "yes"),
            "failure_reason": (failure_row or {}).get("failure_reason", "")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--targets", default="", help="目标 CSV，用于联结 flags 等元数据")
    ap.add_argument("--home-only", action="store_true",
                    help="只用首页出现的资源（把 +links 数据降到仅首页口径）")
    ap.add_argument("--suffix", default="",
                    help="输出文件名后缀（如 _home），避免不同口径互相覆盖")
    ap.add_argument("--dep-categories", default="",
                    help="categorize_deps.py 输出的 dep_categories.csv（host,vt_class）；"
                         "提供后 partial_kind 用资源类型×分类联合判定")
    args = ap.parse_args()
    if args.dep_categories:
        for r in read_csv(Path(args.dep_categories)):
            DEP_CATEGORIES[r["host"]] = r["vt_class"]
    sfx = args.suffix or ("_home" if args.home_only else "")

    run_dir = Path(args.run_dir)
    run_name = run_dir.name
    res_rows = read_csv(run_dir / "resources.csv")
    if args.home_only:            # 旧数据无 source_page 列 → 视为 home
        res_rows = [r for r in res_rows
                    if r.get("source_page", "home") in ("home", "")]
    fail_rows = read_csv(run_dir / "failures.csv")
    if not res_rows and not fail_rows:
        sys.exit(f"no data in {run_dir}")

    target_meta = {}
    if args.targets:
        for r in read_csv(Path(args.targets)):
            target_meta[r["domain"]] = r

    by_site = defaultdict(list)
    for r in res_rows:
        by_site[r["site"]].append(r)
    fail_by_site = {}
    for r in fail_rows:                      # 同站多条失败取最后一次
        fail_by_site[r["site"]] = r

    all_sites = list(dict.fromkeys(list(by_site) + list(fail_by_site)))
    out_rows = []
    for site in all_sites:
        rows = by_site.get(site, [])
        fr = fail_by_site.get(site)
        base_src = rows[0] if rows else fr
        tm = target_meta.get(site, {})
        out = {"site": site,
               "country": base_src.get("country", ""),
               "in_country_pos": base_src.get("in_country_pos", ""),
               "vantage": base_src.get("vantage", ""),
               **classify_site(rows, fr),
               "crux_country_bucket": tm.get("crux_country_bucket", ""),
               "flags": tm.get("flags", ""),
               "list_source": tm.get("list_source", ""),
               "classification_method": tm.get("classification_method", "")}
        out_rows.append(out)

    proc_dir = REPO_ROOT / "data/processed" / run_name
    proc_dir.mkdir(parents=True, exist_ok=True)
    with open(proc_dir / f"site_classification{sfx}.csv", "w", newline="",
              encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=OUT_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    # 每国汇总
    res_dir = REPO_ROOT / "results" / run_name
    res_dir.mkdir(parents=True, exist_ok=True)
    countries = list(dict.fromkeys(r["country"] for r in out_rows))
    sum_cols = ["country", "n_sites", "loading_failure", "measured",
                "dns_full", "dns_partial", "dns_ipv4_only",
                "reach_full", "reach_partial", "reach_ipv4_only",
                "fp_full", "fp_partial", "third_party_only_partial",
                "content_full", "content_full_upper", "content_partial",
                "partial_functional", "partial_decorative", "partial_unknown",
                "aaaa_but_unreachable", "load_incomplete",
                "initial_aaaa_rate", "loss_rate"]
    with open(res_dir / f"summary_by_country{sfx}.csv", "w", newline="",
              encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=sum_cols)
        w.writeheader()
        for c in countries + ["TOTAL"]:
            sub = out_rows if c == "TOTAL" else [r for r in out_rows
                                                 if r["country"] == c]
            n = len(sub)
            lf = sum(1 for r in sub if r["class_dns"] == "loading_failure")
            meas = n - lf
            row = {"country": c, "n_sites": n, "loading_failure": lf,
                   "measured": meas,
                   "dns_full": sum(1 for r in sub if r["class_dns"] == "full"),
                   "dns_partial": sum(1 for r in sub if r["class_dns"] == "partial"),
                   "dns_ipv4_only": sum(1 for r in sub
                                        if r["class_dns"] == "ipv4_only"),
                   "reach_full": sum(1 for r in sub if r["class_reach"] == "full"),
                   "reach_partial": sum(1 for r in sub
                                        if r["class_reach"] == "partial"),
                   "reach_ipv4_only": sum(1 for r in sub
                                          if r["class_reach"] == "ipv4_only"),
                   "fp_full": sum(1 for r in sub if r["class_dns_fp"] == "full"),
                   "fp_partial": sum(1 for r in sub if r["class_dns_fp"] == "partial"),
                   "third_party_only_partial": sum(1 for r in sub
                                                   if r["class_dns"] == "partial"
                                                   and r["class_dns_fp"] == "full"),
                   "content_full": sum(1 for r in sub if r["class_dns_content"] == "full"),
                   "content_full_upper": sum(1 for r in sub
                                             if r["class_dns_content_upper"] == "full"),
                   "content_partial": sum(1 for r in sub
                                          if r["class_dns_content"] == "partial"),
                   "partial_functional": sum(1 for r in sub if r["partial_kind"] == "functional"),
                   "partial_decorative": sum(1 for r in sub if r["partial_kind"] == "decorative"),
                   "partial_unknown": sum(1 for r in sub if r["partial_kind"] == "unknown"),
                   "aaaa_but_unreachable": sum(1 for r in sub
                                               if r["aaaa_but_unreachable"] == "yes"),
                   "load_incomplete": sum(1 for r in sub
                                          if r["load_incomplete"] == "yes"),
                   "initial_aaaa_rate": round(sum(1 for r in sub
                                                  if r["home_AAAA"] == "yes")
                                              / meas, 3) if meas else "",
                   "loss_rate": round(lf / n, 3) if n else ""}
            w.writerow(row)
    print(f"sites={len(out_rows)} -> {proc_dir/f'site_classification{sfx}.csv'}")
    print(f"summary -> {res_dir/f'summary_by_country{sfx}.csv'}")


if __name__ == "__main__":
    main()
