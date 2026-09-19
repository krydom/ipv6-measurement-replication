#!/usr/bin/env python3
"""结构分析：一国的 IPv6 采用率"由什么构成"（托管 / 依赖结构 / 组织类型 / 第三方生态 / 反事实）。

只用现有测量输出（不需要外部 IP→ASN 库；/32 前缀归属用 RDAP 人工核对后写死在 PREFIX_OWNERS）。
输入：data/raw/<run>/resources.csv、data/processed/<run>/site_classification{,_home}.csv、
      data/processed/dep_categories.csv（可选，用于反事实表的类别标注）。
输出：results/structure/<run>/report.md + 各节 CSV。

各节（对应 docs/findings.md A12–A19）：
  1 Cloudflare 前置 × IPv6           首页 A 记录落在 Cloudflare 公布网段 → "代理式 IPv6"份额
  2 AAAA 首页的 IPv6 /32 集中度      各国有 AAAA 的站落在哪些前缀（谁在提供 IPv6）
  3 AAAA-but-unreachable 的前缀聚类  不可达站按 /32 分布与该前缀的不可达率
  4 依赖数 × 分类                    full 是否只是小站现象
  5 首页 vs 首页+5内链               内链把多少 home-full 拉成 partial
  6 结构化二级域 = 组织类型          co/or/ac/go 等 × 三层口径（JP/KR/CN/UK/IN）
  7 软失败                           成功站的主文档状态码 / http-only 入口
  8 跨域重定向 / apex-www 不一致     DNS 与域名运营习惯
  9 第三方生态                       嵌入率 top 主机及其 AAAA、第三方 TLD 构成、集中度
 10 反事实                           若某主机 / 某公司补上 AAAA，多少 partial 站升 full（贪心排序）
 11 apex 陷阱                        full/partial 站里 apex 有 A 无 AAAA（IPv6-only 用户敲裸域名到不了）
 12 平台化                           建站平台指纹（Shopify/Wix/Cafe24/Bitrix…）× IPv6：平台替站长做了决定
用法：
  python code/analysis/structure_report.py --run-dir data/raw/<run> [--dep-categories ...] [--out ...]
"""
import argparse
import csv
import ipaddress
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import tldextract

REPO_ROOT = Path(__file__).resolve().parents[2]
_ex = tldextract.TLDExtract(suffix_list_urls=())
COUNTRIES = ["Japan", "China", "Korea", "USA", "Germany", "India", "France", "Italy", "UK", "Russia"]

# Cloudflare 公布的 IPv4 网段（https://www.cloudflare.com/ips-v4，多年稳定）
CLOUDFLARE_V4 = [ipaddress.ip_network(x) for x in (
    "173.245.48.0/20 103.21.244.0/22 103.22.200.0/22 103.31.4.0/22 141.101.64.0/18 108.162.192.0/18 "
    "190.93.240.0/20 188.114.96.0/20 197.234.240.0/22 198.41.128.0/17 162.158.0.0/15 104.16.0.0/13 "
    "104.24.0.0/14 172.64.0.0/13 131.0.72.0/22").split()]

# IPv6 /32 → 运营者（RDAP 核对，2026-09-19）；未列出的前缀原样输出
PREFIX_OWNERS = {
    "2606:4700::/32": "Cloudflare", "2a06:98c0::/32": "Cloudflare",
    "2600:9000::/32": "Amazon CloudFront", "2600:140b::/32": "Akamai", "2a04:4e42::/32": "Fastly",
    "2620:127::/32": "Shopify", "2620:cb::/32": "Webflow", "2603:1061::/32": "Microsoft",
    "2a01:4f8::/32": "Hetzner (DE)", "2001:41d0::/32": "OVH (FR)", "2a00:6d40::/32": "Aruba (IT)",
    "2a02:4780::/32": "Hostinger", "2400:52e0::/32": "Bunny CDN",
    "2001:250::/32": "CERNET (CN)", "2001:da8::/32": "CERNET2 (CN)", "2409:8c6a::/32": "China Mobile",
    "240e:604::/32": "China Telecom", "240e:66b::/32": "China Telecom", "240e:95e::/32": "China Telecom",
    "240e:644::/32": "China Telecom", "240e:6b1::/32": "China Telecom",
    "240d:c010::/32": "Alibaba Cloud (SG, Aceville)", "2607:3f40::/32": "Alibaba Cloud (US, Meteverse)",
    "2a00:f940::/32": "Reg.ru (RU)", "2a03:6f00::/32": "Timeweb (RU)", "2a00:15f8::/32": "Masterhost (RU)",
    "2a00:ab00::/32": "Selectel (RU)",
    "2404:6800::/32": "Google", "2a00:1450::/32": "Google", "2607:f8b0::/32": "Google",
}
SLD_TYPES = {
    "Japan": {"co.jp": "company", "or.jp": "org", "ac.jp": "academic", "go.jp": "gov", "lg.jp": "localgov",
              "ne.jp": "network", "ed.jp": "school", "gr.jp": "group"},
    "Korea": {"co.kr": "company", "or.kr": "org", "ac.kr": "academic", "go.kr": "gov", "ne.kr": "network",
              "re.kr": "research", "pe.kr": "personal", "es.kr": "school", "hs.kr": "school", "ms.kr": "school",
              "kg.kr": "school", "sc.kr": "school"},
    "China": {"com.cn": "company", "gov.cn": "gov", "edu.cn": "academic", "org.cn": "org", "net.cn": "network",
              "ac.cn": "academic"},
    "UK": {"co.uk": "company", "org.uk": "org", "ac.uk": "academic", "gov.uk": "gov", "nhs.uk": "public_service",
           "police.uk": "public_service", "sch.uk": "school", "ltd.uk": "company", "plc.uk": "company",
           "me.uk": "personal"},
    "India": {"co.in": "company", "org.in": "org", "ac.in": "academic", "gov.in": "gov", "edu.in": "academic",
              "nic.in": "gov", "res.in": "research", "net.in": "network", "ind.in": "personal", "firm.in": "company"},
}
CC_TLD = {"Japan": "jp", "Korea": "kr", "China": "cn", "UK": "uk", "India": "in"}

# 建站平台 / SaaS 指纹（资源 URL 或主机；自托管 WordPress 只认第一方 URL 里的 wp-content）
import re
PLATFORM_SIGS = [(n, re.compile(pat)) for n, pat in [
    ("Shopify", r"cdn\.shopify\.com|shopifysvc\.com|myshopify\.com|shopifycdn"),
    ("Wix", r"wixstatic\.com|parastorage\.com|wixsite|wix\.com/"),
    ("Squarespace", r"squarespace\.com|sqspcdn\.com|squarespace-cdn"),
    ("Webflow", r"website-files\.com|webflow\.com"),
    ("WordPress.com", r"wp\.com/|wordpress\.com"),
    ("Weebly", r"weebly\.com|editmysite\.com"),
    ("GoDaddy Builder", r"img1\.wsimg\.com|secureserver\.net"),
    ("HubSpot CMS", r"hubspotusercontent|hs-sites\.com|hubspot\.net"),
    ("Duda", r"duda\.co|multiscreensite\.com"),
    ("Jimdo", r"jimdo\.com|jimcdn\.com"),
    ("Tilda (RU)", r"tildacdn|tilda\.ws"),
    ("Bitrix (RU)", r"bitrix"),
    ("uCoz/uKit (RU)", r"ucoz|ukit"),
    ("Cafe24 (KR)", r"cafe24\.com|cafe24img\.com"),
    ("Imweb (KR)", r"imweb\.me|cdn\.imweb"),
    ("Naver Modoo (KR)", r"modoo\.at"),
    ("BASE (JP)", r"thebase\.in|base\.ec"),
    ("Ameba (JP)", r"ameblo\.jp|ameba\.jp"),
    ("Hatena (JP)", r"hatena\.ne\.jp|hatenablog"),
    ("Blogger", r"blogger\.com|blogspot"),
    ("Framer", r"framer\.com|framerusercontent"),
    ("Strikingly", r"strikingly"),
    ("WordPress (self-hosted)", r"/wp-content/|/wp-includes/"),
]]

# 反事实的组织归并：阻塞主机的 eTLD+1 → 公司（未列出的按 eTLD+1 自成一组）
ORG_OF = {}
for org, doms in {
    "Google": "doubleclick.net googleadservices.com googlesyndication.com google.com google-analytics.com googletagmanager.com "
              "gstatic.com googleapis.com youtube.com ggpht.com 2mdn.net google.co.jp googleusercontent.com googlevideo.com "
              "gvt1.com googleadsserving.cn google.cn recaptcha.net",
    "Cloudflare": "cloudflare.com cloudflareinsights.com cloudflare.net cdnjs.com",
    "Microsoft": "clarity.ms bing.com microsoft.com msn.com linkedin.com azureedge.net azure.com adnxs.com live.com office.net "
                 "microsoftonline.com azurefd.net windows.net licdn.com",
    "Shopify": "shopify.com shopifysvc.com shopifycdn.com myshopify.com",
    "Meta": "facebook.net facebook.com fbcdn.net instagram.com",
    "Amazon": "amazonaws.com cloudfront.net amazon-adsystem.com amazon.com media-amazon.com",
    "The Trade Desk": "adsrvr.org",
    "Magnite": "rubiconproject.com",
    "PubMatic": "pubmatic.com",
    "OpenX": "openx.net",
    "Index Exchange": "casalemedia.com",
    "Adobe": "demdex.net adobedtm.com omtrdc.net adobe.com typekit.net",
    "Baidu": "baidu.com bdstatic.com bdimg.com",
    "Yandex": "yandex.ru yandex.net yastatic.net",
    "VK": "mail.ru vk.com userapi.com",
    "TikTok": "tiktok.com byteoversea.com ttwstatic.com",
    "Automattic": "wp.com w.org gravatar.com",
    "Klaviyo": "klaviyo.com",
    "Criteo": "criteo.com criteo.net",
    "Taboola": "taboola.com",
    "ID5": "id5-sync.com",
    "LiveRamp": "rlcdn.com",
    "Tapad": "tapad.com",
    "Yahoo": "yahoo.com yimg.com yimg.jp yahoo.co.jp yahooapis.jp",
}.items():
    for d in doms.split():
        ORG_OF[d] = org


def read_csv(p):
    p = Path(p)
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pct(a, b):
    return f"{a / b:.1%}" if b else "-"


def is_cloudflare(ip):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(a in n for n in CLOUDFLARE_V4)


def p32(ip6):
    try:
        return str(ipaddress.ip_network(ip6 + "/32", strict=False))
    except ValueError:
        return ""


def label(prefix):
    o = PREFIX_OWNERS.get(prefix)
    return f"{prefix} {o}" if o else prefix


def etld1(h):
    return _ex(h).top_domain_under_public_suffix or h


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--dep-categories", default=str(REPO_ROOT / "data/processed/dep_categories.csv"))
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    run = Path(args.run_dir)
    name = run.name
    out = Path(args.out) if args.out else REPO_ROOT / "results/structure" / name
    out.mkdir(parents=True, exist_ok=True)

    proc = REPO_ROOT / "data/processed" / name
    cls = {r["site"]: r for r in read_csv(proc / "site_classification.csv")}
    home = {r["site"]: r for r in read_csv(proc / "site_classification_home.csv")}
    cats = {r["host"]: r["vt_class"] for r in read_csv(args.dep_categories)}
    meas = [r for r in cls.values() if r["class_dns"] != "loading_failure"]
    byc = defaultdict(list)
    for r in meas:
        byc[r["country"]].append(r)
    countries = [c for c in COUNTRIES if c in byc] or sorted(byc)

    # ---- 一次遍历 resources.csv
    home_ip = defaultdict(list)              # country -> [(site, A, AAAA, reach, meta)]
    seen_home = set()
    tp_sites = defaultdict(lambda: defaultdict(set))   # country -> host -> sites
    tp_aaaa = {}
    tp_tld = defaultdict(Counter)
    blockers = {}                            # partial site -> set(hosts without AAAA)（依赖规则同 classify.py）
    platform = {}                            # site -> 建站平台
    site_hosts = defaultdict(dict)
    with open(run / "resources.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s = r["site"]
            m = cls.get(s)
            if not m or m["class_dns"] == "loading_failure":
                continue
            c = r["country"]
            h = r["resource_domain"]
            if h == m["home_host"] and s not in seen_home:
                seen_home.add(s)
                home_ip[c].append((s, r["resource_A"].split(";")[0], r["resource_AAAA"].split(";")[0],
                                   r["resource_ipv6_reachable"], m, bool(r["initial_A"]), bool(r["initial_AAAA"])))
            if s not in platform:
                u = r["resource_url"]
                for pname, pat in PLATFORM_SIGS:
                    if pat.search(u) or pat.search(h):
                        if pname.startswith("WordPress (self") and r["first_party"] != "yes":
                            continue
                        platform[s] = pname
                        break
            if r["first_party"] == "no":
                tp_sites[c][h].add(s)
                tp_aaaa[h] = bool(r["resource_AAAA"])
                tp_tld[c][_ex(h).suffix.split(".")[-1]] += 1
            if m["class_dns"] == "partial" and h not in site_hosts[s]:
                site_hosts[s][h] = r
    for s, hs in site_hosts.items():
        hh = cls[s]["home_host"]
        bl = set()
        for h, r in hs.items():
            if h != hh and r["resource_type"] == "document" and str(r["http_status"]).startswith("3"):
                continue
            if not r["resource_AAAA"]:
                bl.add(h)
        blockers[s] = bl
    site_hosts.clear()

    md = [f"# 结构分析报告 — {name}", "",
          "一国的 IPv6 采用率由什么构成：托管方式、依赖结构、组织类型、第三方生态，以及「补上哪些主机最划算」的反事实。"
          "只用本轮测量输出；/32 前缀归属经 RDAP 核对（`PREFIX_OWNERS`）。分母 = 成功站，依赖规则同 classify.py。", ""]

    # 1 Cloudflare
    md += ["## 1. Cloudflare 前置 × IPv6（按首页 A 记录是否落在 Cloudflare 网段）", "",
           "CF 默认开启 IPv6 → 「CF 站无 AAAA」= 站长主动关闭（CF 面板 IPv6 Compatibility 开关），是能测出的唯一「主动抵触」指标。", "",
           "| 国家 | 成功站 | CF 前置 | CF 站 AAAA | **CF 站主动关闭 IPv6** | CF 站 full | 非 CF 站 AAAA | 非 CF 站 full | 全国 AAAA 站中非 CF 占比 |",
           "|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for c in countries:
        L = home_ip[c]
        cf = [x for x in L if is_cloudflare(x[1])]
        ncf = [x for x in L if not is_cloudflare(x[1])]
        aaaa_all = sum(1 for x in L if x[2])
        vals = [len(L), len(cf), sum(1 for x in cf if x[2]), sum(1 for x in cf if x[4]["class_dns"] == "full"),
                sum(1 for x in ncf if x[2]), sum(1 for x in ncf if x[4]["class_dns"] == "full"), aaaa_all]
        rows.append([c] + vals)
        md.append(f"| {c} | {len(L):,} | {pct(len(cf), len(L))} | {pct(vals[2], len(cf))} | **{pct(len(cf) - vals[2], len(cf))}** | {pct(vals[3], len(cf))} | "
                  f"{pct(vals[4], len(ncf))} | {pct(vals[5], len(ncf))} | {pct(vals[4], aaaa_all)} |")
    write_csv(out / "cloudflare_by_country.csv",
              ["country", "measured", "cf_sites", "cf_aaaa", "cf_full", "noncf_aaaa", "noncf_full", "aaaa_all"], rows)
    md.append("")

    # 2 prefix concentration
    md += ["## 2. 有 AAAA 的首页落在哪些 IPv6 /32（谁在提供这个国家的 IPv6）", "",
           "| 国家 | AAAA 站 | top-5 覆盖 | top-5 前缀（占该国 AAAA 站比） |", "|---|---|---|---|"]
    rows = []
    for c in countries:
        L = [x for x in home_ip[c] if x[2]]
        cnt = Counter(p32(x[2]) for x in L)
        cnt.pop("", None)
        top = cnt.most_common(8)
        md.append(f"| {c} | {len(L):,} | {pct(sum(v for _, v in top[:5]), len(L))} | "
                  + "; ".join(f"{label(k)} {pct(v, len(L))}" for k, v in top[:5]) + " |")
        for k, v in top:
            rows.append([c, k, PREFIX_OWNERS.get(k, ""), v, round(v / len(L), 4) if L else ""])
    write_csv(out / "prefix_top.csv", ["country", "prefix", "owner", "sites", "share_of_aaaa_sites"], rows)
    md.append("")

    # 3 ABU clusters
    md += ["## 3. AAAA-but-unreachable 站的前缀聚类（不可达站 ≥ 20 的国家）", ""]
    rows = []
    for c in countries:
        abu = [x for x in home_ip[c] if x[4]["aaaa_but_unreachable"] == "yes" and x[2]]
        if len(abu) < 20:
            continue
        ok = [x for x in home_ip[c] if x[4]["aaaa_but_unreachable"] == "no" and x[2]]
        c6 = Counter(p32(x[2]) for x in abu)
        c6ok = Counter(p32(x[2]) for x in ok)
        md.append(f"**{c}**（n={len(abu)}）：" + "; ".join(
            f"{label(k)} {v}/{v + c6ok[k]} 不可达" for k, v in c6.most_common(6)))
        md.append("")
        for k, v in c6.most_common(10):
            rows.append([c, k, PREFIX_OWNERS.get(k, ""), v, v + c6ok[k]])
    write_csv(out / "unreachable_by_prefix.csv", ["country", "prefix", "owner", "unreachable", "aaaa_sites"], rows)

    # 4 deps × class
    md += ["## 4. 依赖数 × 分类：full 是不是小站现象", "",
           "| 国家 | full 站依赖数中位数 | partial | ipv4_only |", "|---|---|---|---|"]
    for c in countries + ["ALL"]:
        sub = meas if c == "ALL" else byc[c]
        cells = []
        for k in ["full", "partial", "ipv4_only"]:
            s = [int(r["n_hosts"]) for r in sub if r["class_dns"] == k]
            cells.append(f"{statistics.median(s):.0f}" if s else "-")
        md.append(f"| {c} | " + " | ".join(cells) + " |")
    md += ["", "| 依赖主机数 | 站数 | 首页 AAAA | full | partial |", "|---|---|---|---|---|"]
    rows = []
    for lo, hi in [(1, 1), (2, 5), (6, 10), (11, 20), (21, 50), (51, 10 ** 9)]:
        s = [r for r in meas if lo <= int(r["n_hosts"]) <= hi]
        a = sum(1 for r in s if r["home_AAAA"] == "yes")
        fu = sum(1 for r in s if r["class_dns"] == "full")
        pa = sum(1 for r in s if r["class_dns"] == "partial")
        lab = f"{lo}–{hi}" if hi < 10 ** 9 else f"{lo}+"
        md.append(f"| {lab} | {len(s):,} | {pct(a, len(s))} | {pct(fu, len(s))} | {pct(pa, len(s))} |")
        rows.append([lab, len(s), a, fu, pa])
    write_csv(out / "deps_vs_class.csv", ["n_hosts_bin", "sites", "home_aaaa", "full", "partial"], rows)
    md.append("")

    # 5 home vs links
    if home:
        md += ["## 5. 首页 vs 首页+5内链：内链把多少 home-full 站拉成 partial", "",
               "| 国家 | 仅首页 full | +内链 full | home-full 中被内链拉成 partial | 依赖数中位数 首页 / +内链 |",
               "|---|---|---|---|---|"]
        rows = []
        for c in countries:
            sub = [r for r in byc[c] if r["site"] in home]
            hf = [r for r in sub if home[r["site"]]["class_dns"] == "full"]
            lf = sum(1 for r in sub if r["class_dns"] == "full")
            drop = sum(1 for r in hf if r["class_dns"] == "partial")
            mh = statistics.median(int(home[r["site"]]["n_hosts"]) for r in sub)
            ml = statistics.median(int(r["n_hosts"]) for r in sub)
            md.append(f"| {c} | {pct(len(hf), len(sub))} | {pct(lf, len(sub))} | {pct(drop, len(hf))} | {mh:.0f} / {ml:.0f} |")
            rows.append([c, len(sub), len(hf), lf, drop, mh, ml])
        write_csv(out / "home_vs_links.csv",
                  ["country", "sites", "home_full", "links_full", "home_full_to_partial", "median_hosts_home",
                   "median_hosts_links"], rows)
        md.append("")

    # 6 org types
    md += ["## 6. 结构化二级域 = 组织类型 × 三层口径（注册体系编码组织类型的五国）", "",
           "| 国家 | 类型 | 站数 | AAAA | A-full | partial | C-full |", "|---|---|---|---|---|---|---|"]
    rows = []
    for c, m in SLD_TYPES.items():
        if c not in byc:
            continue
        g = defaultdict(list)
        for r in byc[c]:
            d = r["site"]
            sld = ".".join(d.split(".")[-2:])
            tld = d.split(".")[-1]
            g[m.get(sld, f"flat(.{tld})" if tld == CC_TLD[c] else "flat(other)")].append(r)
        for k, s in sorted(g.items(), key=lambda kv: -len(kv[1])):
            if len(s) < 30:
                continue
            a = sum(1 for r in s if r["home_AAAA"] == "yes")
            fu = sum(1 for r in s if r["class_dns"] == "full")
            pa = sum(1 for r in s if r["class_dns"] == "partial")
            cf = sum(1 for r in s if r["class_dns_fp"] == "full")
            md.append(f"| {c} | {k} | {len(s):,} | {pct(a, len(s))} | {pct(fu, len(s))} | {pct(pa, len(s))} | {pct(cf, len(s))} |")
            rows.append([c, k, len(s), a, fu, pa, cf])
    write_csv(out / "org_type_by_sld.csv", ["country", "org_type", "sites", "aaaa", "full", "partial", "fp_full"], rows)
    md.append("")

    # 7 soft failures
    md += ["## 7. 软失败：成功站的主文档状态码与 http-only 入口", "",
           "| 国家 | http-only 入口 | 2xx | 4xx | 5xx | 无状态码 |", "|---|---|---|---|---|---|"]
    rows = []
    for c in countries:
        sub = byc[c]
        http = sum(1 for r in sub if r["final_url"].startswith("http://"))
        st = Counter((r["main_status"] or "")[:1] for r in sub)
        md.append(f"| {c} | {pct(http, len(sub))} | {pct(st['2'], len(sub))} | {pct(st['4'], len(sub))} | "
                  f"{pct(st['5'], len(sub))} | {pct(st[''], len(sub))} |")
        rows.append([c, len(sub), http, st["2"], st["3"], st["4"], st["5"], st[""]])
    write_csv(out / "soft_failures.csv", ["country", "measured", "http_only", "s2xx", "s3xx", "s4xx", "s5xx", "blank"], rows)
    md.append("")

    # 8 redirects / apex-www
    md += ["## 8. 跨域重定向与 apex–落地主机 AAAA 不一致", "",
           "| 国家 | 跨 eTLD+1 重定向 | 其 AAAA | 同域站 AAAA | 落地后缀 top-3 | apex 有 AAAA 落地无 | apex 无 AAAA 落地有 |",
           "|---|---|---|---|---|---|---|"]
    rows = []
    for c in countries:
        sub = byc[c]
        x = [r for r in sub if r["home_host"] and etld1(r["home_host"]) != etld1(r["site"])]
        xs = set(r["site"] for r in x)
        same = [r for r in sub if r["site"] not in xs]
        tld = Counter(_ex(r["home_host"]).suffix for r in x)
        both = [r for r in sub if r["initial_AAAA"] and r["home_AAAA"]]
        a_not_h = sum(1 for r in both if r["initial_AAAA"] == "yes" and r["home_AAAA"] == "no")
        h_not_a = sum(1 for r in both if r["initial_AAAA"] == "no" and r["home_AAAA"] == "yes")
        md.append(f"| {c} | {pct(len(x), len(sub))} | {pct(sum(1 for r in x if r['home_AAAA'] == 'yes'), len(x))} | "
                  f"{pct(sum(1 for r in same if r['home_AAAA'] == 'yes'), len(same))} | "
                  + ", ".join(f"{k} {v}" for k, v in tld.most_common(3)) + f" | {pct(a_not_h, len(both))} | {pct(h_not_a, len(both))} |")
        rows.append([c, len(sub), len(x), sum(1 for r in x if r["home_AAAA"] == "yes"), a_not_h, h_not_a])
    write_csv(out / "redirects_apex.csv", ["country", "measured", "cross_domain", "cross_domain_aaaa", "apex_aaaa_home_not", "home_aaaa_apex_not"], rows)
    md.append("")

    # 9 third-party ecosystems
    md += ["## 9. 第三方生态：嵌入率 top-8 主机（✓ 有 AAAA / ✗ 无）、第三方 TLD 构成、集中度", ""]
    rows, rows2 = [], []
    for c in countries:
        n = len(byc[c])
        top = sorted(tp_sites[c].items(), key=lambda kv: -len(kv[1]))[:10]
        md.append(f"- **{c}**：" + "; ".join(f"{h} {pct(len(s), n)}{'✓' if tp_aaaa[h] else '✗'}" for h, s in top[:8]))
        for h, s in top:
            rows.append([c, h, len(s), round(len(s) / n, 4), "yes" if tp_aaaa[h] else "no", cats.get(h, "")])
        sizes = sorted((len(s) for s in tp_sites[c].values()), reverse=True)
        tot = sum(sizes)
        acc = k50 = k80 = 0
        for i, v in enumerate(sizes, 1):
            acc += v
            if not k50 and acc >= 0.5 * tot:
                k50 = i
            if not k80 and acc >= 0.8 * tot:
                k80 = i
                break
        tl = tp_tld[c]
        ttot = sum(tl.values())
        rows2.append([c, len(sizes), tot, k50, k80] + [f"{k}:{v / ttot:.3f}" for k, v in tl.most_common(5)])
    md += ["", "| 国家 | 唯一第三方主机 | 主机×站对 | 覆盖 50% 所需主机 | 覆盖 80% | 第三方 TLD top-5 |", "|---|---|---|---|---|---|"]
    for r in rows2:
        md.append(f"| {r[0]} | {r[1]:,} | {r[2]:,} | {r[3]} | {r[4]} | {', '.join(x.replace(':', ' ') for x in r[5:])} |")
    write_csv(out / "third_party_top.csv", ["country", "host", "sites", "share", "aaaa", "class"], rows)
    write_csv(out / "third_party_concentration.csv",
              ["country", "unique_hosts", "pairs", "hosts_for_50pct", "hosts_for_80pct", "tld1", "tld2", "tld3", "tld4", "tld5"], rows2)
    md.append("")

    # 10 counterfactual greedy
    md += ["## 10. 反事实：若这些主机补上 AAAA，多少 partial 站升为 full（贪心，累计）", "",
           "阻塞者 = partial 站依赖集合里无 AAAA 的主机（含第一方子域）。每步「修复」一个主机，统计阻塞集合清空（升 full）的站数；贪心取立刻升 full 最多者，并列看拖累数。", ""]

    def greedy(sites, kmax=100, by="flips"):
        """by="drag"：每步修拖累最多的主机（覆盖贪心）；by="flips"：每步修能让最多站立刻升 full 的主机
        （按"该主机是唯一剩余阻塞者"的站数），并列时看拖累数。"""
        bl = {s: set(blockers[s]) for s in sites if s in blockers}
        drag = Counter(h for b in bl.values() for h in b)
        fixed, flipped, steps = [], 0, []
        for k in range(1, kmax + 1):
            if not drag:
                break
            if by == "flips":
                sole = Counter(next(iter(b)) for b in bl.values() if len(b) == 1)
                h = max(drag, key=lambda x: (sole[x], drag[x]))
                d = drag[h]
            else:
                h, d = drag.most_common(1)[0]
            fixed.append(h)
            for s, b in bl.items():
                if h in b:
                    b.discard(h)
                    if not b:
                        flipped += 1
            drag = Counter(x for b in bl.values() for x in b)
            steps.append((k, h, d, flipped))
        return steps

    rows = []
    n_all = len(meas)
    full_all = sum(1 for r in meas if r["class_dns"] == "full")
    partial_sites = [r["site"] for r in meas if r["class_dns"] == "partial"]
    nb = Counter(len(blockers[s]) for s in partial_sites if s in blockers)
    md += [f"partial 站的阻塞者个数分布：1 个 {pct(nb[1], len(partial_sites))}、2 个 {pct(nb[2], len(partial_sites))}、"
           f"3–5 个 {pct(sum(nb[i] for i in range(3, 6)), len(partial_sites))}、≥6 个 "
           f"{pct(sum(v for k, v in nb.items() if k >= 6), len(partial_sites))}（中位数 "
           f"{statistics.median(len(blockers[s]) for s in partial_sites if s in blockers):.0f}）。", ""]
    steps = greedy(partial_sites)
    md += [f"**全体**（成功站 {n_all:,}，现 full {pct(full_all, n_all)}；贪心 = 每步修「立刻让最多站升 full」的主机）：", "",
           "| 修复主机数 k | 第 k 个主机 | 其拖累站数 | 累计升 full | full 率变为 |", "|---|---|---|---|---|"]
    for k, h, d, fl in steps:
        rows.append(["ALL", k, h, cats.get(h, "first_party" if h not in tp_aaaa else ""), d, fl])
        if k in (1, 2, 3, 4, 5, 10, 20, 50, 100):
            md.append(f"| {k} | {h} | {d:,} | {fl:,} | {pct(full_all + fl, n_all)} |")
    md.append("")
    if len(countries) > 1:
        md += ["各国修复 top-10 主机后（同一贪心）：", "", "| 国家 | 现 full | 修 1 个后 | 修 5 个后 | 修 10 个后 | 前 3 个主机 |", "|---|---|---|---|---|---|"]
        for c in countries:
            sub = byc[c]
            n = len(sub)
            fu = sum(1 for r in sub if r["class_dns"] == "full")
            st = greedy([r["site"] for r in sub if r["class_dns"] == "partial"], kmax=10)
            for k, h, d, fl in st:
                rows.append([c, k, h, cats.get(h, ""), d, fl])
            g = {k: fl for k, _, _, fl in st}
            md.append(f"| {c} | {pct(fu, n)} | {pct(fu + g.get(1, 0), n)} | {pct(fu + g.get(5, 0), n)} | {pct(fu + g.get(10, 0), n)} | "
                      + ", ".join(h for _, h, _, _ in st[:3]) + " |")
    write_csv(out / "counterfactual_greedy.csv", ["scope", "k", "host", "class", "drag_sites", "cumulative_flipped"], rows)
    md.append("")

    # 组织级：把阻塞主机按公司归并，一次修一家公司的全部主机
    def org(h):
        e = etld1(h)
        return ORG_OF.get(e, e)

    def greedy_org(sites, kmax=15):
        bl = {s: {org(h) for h in blockers[s]} for s in sites if s in blockers}
        flipped, steps = 0, []
        for k in range(1, kmax + 1):
            drag = Counter(o for b in bl.values() for o in b)
            if not drag:
                break
            sole = Counter(next(iter(b)) for b in bl.values() if len(b) == 1)
            o = max(drag, key=lambda x: (sole[x], drag[x]))
            for b in bl.values():
                if o in b:
                    b.discard(o)
                    if not b:
                        flipped += 1
            steps.append((k, o, drag[o], flipped))
        return steps

    st = greedy_org(partial_sites)
    md += ["**组织级**（阻塞主机按公司归并；同一贪心）：", "",
           "| k | 公司 | 拖累站数 | 累计升 full | full 率变为 |", "|---|---|---|---|---|"]
    orows = []
    for k, o, d, fl in st:
        md.append(f"| {k} | {o} | {d:,} | {fl:,} | {pct(full_all + fl, n_all)} |")
        orows.append(["ALL", k, o, d, fl])
    if len(countries) > 1:
        md += ["", "| 国家 | 现 full | 修 1 家后 | 修 3 家后 | 修 5 家后 | 前 3 家 |", "|---|---|---|---|---|---|"]
        for c in countries:
            sub = byc[c]
            n = len(sub)
            fu = sum(1 for r in sub if r["class_dns"] == "full")
            stc = greedy_org([r["site"] for r in sub if r["class_dns"] == "partial"], kmax=5)
            g = {k: fl for k, _, _, fl in stc}
            for k, o, d, fl in stc:
                orows.append([c, k, o, d, fl])
            md.append(f"| {c} | {pct(fu, n)} | {pct(fu + g.get(1, 0), n)} | {pct(fu + g.get(3, 0), n)} | {pct(fu + g.get(5, 0), n)} | "
                      + ", ".join(o for _, o, _, _ in stc[:3]) + " |")
    write_csv(out / "counterfactual_org.csv", ["scope", "k", "org", "drag_sites", "cumulative_flipped"], orows)
    md.append("")

    # 11 apex 陷阱
    md += ["## 11. apex 陷阱：论文口径 full/partial 的站里，用户敲的裸域名（apex）无 AAAA", "",
           "落地主机（多为 www.）有 AAAA 而 apex 没有 → IPv6-only 用户在地址栏敲 example.com 到不了；"
           "apex 有 A 无 AAAA 才是 IPv6 特有的陷阱，apex 完全无地址（www-only 站）对 IPv4 用户同样不可达，分列。", "",
           "| 国家 | full 站 | apex 有 A 无 AAAA | apex 无地址 | partial 站 | apex 有 A 无 AAAA | apex 无地址 |",
           "|---|---|---|---|---|---|---|"]
    rows = []
    for c in countries + ["ALL"]:
        L = [x for cc in (countries if c == "ALL" else [c]) for x in home_ip[cc]]
        cells = [c]
        rec = [c]
        for k in ("full", "partial"):
            sub = [x for x in L if x[4]["class_dns"] == k]
            trap = sum(1 for x in sub if x[5] and not x[6])
            noaddr = sum(1 for x in sub if not x[5] and not x[6])
            cells += [f"{len(sub):,}", pct(trap, len(sub)), pct(noaddr, len(sub))]
            rec += [len(sub), trap, noaddr]
        md.append("| " + " | ".join(cells) + " |")
        rows.append(rec)
    write_csv(out / "apex_trap.csv", ["country", "full", "full_apex_a_only", "full_apex_no_addr", "partial", "partial_apex_a_only",
                                      "partial_apex_no_addr"], rows)
    md.append("")

    # 12 平台化
    md += ["## 12. 平台化：建站平台 / SaaS 指纹 × IPv6（平台替站长做了决定）", "",
           "| 国家 | 平台站占比 | 平台站 AAAA | 平台站 full | 非平台站 AAAA | 非平台站 full | top 平台（占该国比 / 其 AAAA 率） |",
           "|---|---|---|---|---|---|---|"]
    rows = []
    for c in countries + ["ALL"]:
        sub = meas if c == "ALL" else byc[c]
        ps = [r for r in sub if platform.get(r["site"], "").startswith(("Shopify", "Wix", "Squarespace", "Webflow", "WordPress.com", "Weebly",
                                                                        "GoDaddy", "HubSpot", "Duda", "Jimdo", "Tilda", "Bitrix", "uCoz",
                                                                        "Cafe24", "Imweb", "Naver", "BASE", "Ameba", "Hatena", "Blogger",
                                                                        "Framer", "Strikingly"))]
        nps = [r for r in sub if r["site"] not in platform]
        top = Counter(platform[r["site"]] for r in sub if r["site"] in platform).most_common(4)
        tops = []
        for pname, k in top:
            ss = [r for r in sub if platform.get(r["site"]) == pname]
            tops.append(f"{pname} {pct(k, len(sub))} / {pct(sum(1 for r in ss if r['home_AAAA'] == 'yes'), len(ss))}")
        vals = [len(ps), sum(1 for r in ps if r["home_AAAA"] == "yes"), sum(1 for r in ps if r["class_dns"] == "full"),
                len(nps), sum(1 for r in nps if r["home_AAAA"] == "yes"), sum(1 for r in nps if r["class_dns"] == "full")]
        md.append(f"| {c} | {pct(vals[0], len(sub))} | {pct(vals[1], vals[0])} | {pct(vals[2], vals[0])} | {pct(vals[4], vals[3])} | "
                  f"{pct(vals[5], vals[3])} | {'; '.join(tops)} |")
        rows.append([c, len(sub)] + vals)
    write_csv(out / "platforms_by_country.csv", ["country", "measured", "platform_sites", "platform_aaaa", "platform_full",
                                                  "nonplatform_sites", "nonplatform_aaaa", "nonplatform_full"], rows)
    md += ["", "| 平台 | 站数 | AAAA | full | partial |", "|---|---|---|---|---|"]
    prow = []
    for pname, k in Counter(platform.values()).most_common():
        ss = [r for r in meas if platform.get(r["site"]) == pname]
        if len(ss) < 50:
            continue
        a, fu, pa = (sum(1 for r in ss if r["home_AAAA"] == "yes"), sum(1 for r in ss if r["class_dns"] == "full"),
                     sum(1 for r in ss if r["class_dns"] == "partial"))
        md.append(f"| {pname} | {len(ss):,} | {pct(a, len(ss))} | {pct(fu, len(ss))} | {pct(pa, len(ss))} |")
        prow.append([pname, len(ss), a, fu, pa])
    write_csv(out / "platforms.csv", ["platform", "sites", "aaaa", "full", "partial"], prow)
    md.append("")

    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"-> {out / 'report.md'}")


if __name__ == "__main__":
    main()
