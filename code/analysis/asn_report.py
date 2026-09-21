#!/usr/bin/env python3
"""候选 #13：IP→ASN 正式化——「谁在提供各国的 IPv6」（把 A12 的 Cloudflare 判定扩到全部托管商）。

输入
  data/raw/<run>/resources.csv                 每资源一行（resource_A / resource_AAAA 以 ; 分隔）
  data/processed/<run>/site_classification.csv  classify.py 输出（home_host、class_dns）
  data/external/routeviews-<date>/ipasn46_<date>.dat + asnames.json   pyasn 库（RouteViews RIB，见 SOURCE.md）
方法
  每站取首页主机（home_host）的第一个 A / 第一个 AAAA → 最长前缀匹配 origin ASN；多 ASN 组织按 ORG_MAP 归并；
  AS 注册国 = asnames 末尾国家码；"本土" = AS 注册国 == 站点所属国（Cloudflare 等美系 = 外来）。
输出 results/asn/<run>/
  summary_by_country.csv        每国：AAAA 站在本土 AS / Cloudflare / 其他全球 CDN·云 / 其他外来 AS 的份额；IPv4-only 站的本土份额；HHI
  ipv6_providers.csv            每国 AAAA 站的 origin ASN 排名（org、AS 国、份额、累计）
  hosters_ipv6_rate.csv         每国按 IPv4 托管 ASN 排名：站数、其中有 AAAA 的比例（谁托管了很多站却没开 IPv6）
  blockers_by_asn.csv           无 AAAA 的第三方主机按 ASN 汇总：拖住的站数（谁在依赖侧拖后腿）
  report.md
用法
  .venv/bin/python code/analysis/asn_report.py --run 2026-09-02_jp-conoha_sites_10x10000_cnfixed \
      [--ipasn data/external/routeviews-20260904/ipasn46_20260904.dat] [--asnames data/external/routeviews-20260904/asnames.json]
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
COUNTRIES = ["Japan", "China", "Korea", "USA", "Germany", "India", "France", "Italy", "UK", "Russia"]
CC_OF = {"Japan": "JP", "China": "CN", "Korea": "KR", "USA": "US", "Germany": "DE", "India": "IN",
         "France": "FR", "Italy": "IT", "UK": "GB", "Russia": "RU"}

# 多 ASN 组织归并（全球 CDN / 云；ASN 以 asnames.json 自检，见 check_org_map）
ORG_MAP = {
    "Cloudflare": [13335, 209242, 395747, 132892, 203898],
    "Google": [15169, 396982, 19527, 36040, 43515, 139070],
    "Amazon": [16509, 14618, 8987, 7224, 39111, 10124, 38895, 58588, 62785],
    "Akamai": [20940, 16625, 32787, 35994, 63949, 21357, 34164, 12222],
    "Fastly": [54113],
    "Microsoft": [8075, 8068, 8069, 12076, 3598],
    "Alibaba": [45102, 37963, 24429, 134963, 45103, 59028],
    "Tencent": [132203, 45090, 132591],
}
ORG_ALIASES = {"Alibaba": ("alibaba", "taobao", "aliyun"), "Akamai": ("akamai", "linode", "prolexic"),
               "Google": ("google",), "Amazon": ("amazon",), "Microsoft": ("microsoft",), "Tencent": ("tencent",),
               "Cloudflare": ("cloudflare",), "Fastly": ("fastly",)}
GLOBAL_CDN_CLOUD = set(ORG_MAP)   # 「其他全球 CDN·云」= ORG_MAP 里除 Cloudflare 外的
ASN2ORG = {a: o for o, L in ORG_MAP.items() for a in L}


def read_csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(p, header, rows):
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def pct(n, d):
    return f"{100*n/d:.1f}" if d else ""


class ASDB:
    def __init__(self, ipasn, asnames):
        import pyasn
        self.db = pyasn.pyasn(str(ipasn))
        self.names = json.load(open(asnames, encoding="utf-8"))
        self.cache = {}

    def asn(self, ip):
        if not ip:
            return None
        if ip not in self.cache:
            try:
                self.cache[ip] = self.db.lookup(ip)[0]
            except Exception:
                self.cache[ip] = None
        return self.cache[ip]

    def name(self, asn):
        return self.names.get(str(asn), "")

    def cc(self, asn):
        m = re.search(r", ([A-Z]{2})$", self.name(asn))
        return m.group(1) if m else ""

    def org(self, asn):
        """归并后的组织名：ORG_MAP 命中用组织名；否则 asnames 的 org 部分（去掉 ', CC'）。"""
        if asn is None:
            return "(unrouted)"
        if asn in ASN2ORG:
            return ASN2ORG[asn]
        n = self.name(asn)
        if not n:
            return f"AS{asn}"
        n = re.sub(r", [A-Z]{2}$", "", n)
        parts = n.split(" - ", 1)
        return (parts[1] if len(parts) == 2 and parts[1].strip() else parts[0]).strip()[:48]

    def check_org_map(self):
        bad = []
        for org, L in ORG_MAP.items():
            for a in L:
                n = self.name(a)
                if not any(k in n.lower() for k in ORG_ALIASES.get(org, (org.lower(),))):
                    bad.append(f"AS{a} ({org}) -> '{n}'")
        if bad:
            print("ORG_MAP 自检（名称不含组织关键词，请核对）：\n  " + "\n  ".join(bad), file=sys.stderr)


def bucket(org, as_cc, site_cc):
    if org == "Cloudflare":
        return "cloudflare"
    if org in GLOBAL_CDN_CLOUD:
        return "global_cdn_cloud"
    if as_cc and as_cc == site_cc:
        return "domestic"
    return "other_foreign"


def hhi(counter):
    tot = sum(counter.values())
    return round(sum((v / tot) ** 2 for v in counter.values()) * 10000) if tot else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--raw-dir", default=None, help="默认 data/raw/<run>")
    ap.add_argument("--processed-dir", default=None, help="默认 data/processed/<run>")
    ap.add_argument("--ipasn", default=str(REPO_ROOT / "data/external/routeviews-20260904/ipasn46_20260904.dat"))
    ap.add_argument("--asnames", default=str(REPO_ROOT / "data/external/routeviews-20260904/asnames.json"))
    ap.add_argument("--top", type=int, default=15)
    a = ap.parse_args()
    raw = Path(a.raw_dir) if a.raw_dir else REPO_ROOT / "data/raw" / a.run
    proc = Path(a.processed_dir) if a.processed_dir else REPO_ROOT / "data/processed" / a.run
    out = REPO_ROOT / "results/asn" / a.run; out.mkdir(parents=True, exist_ok=True)

    db = ASDB(a.ipasn, a.asnames); db.check_org_map()
    cls = {r["site"]: r for r in read_csv(proc / "site_classification.csv")}
    countries = [c for c in COUNTRIES if any(r["country"] == c for r in cls.values())] or sorted({r["country"] for r in cls.values()})

    home = {}                                     # site -> (country, a_ip, aaaa_ip)
    blk_sites = defaultdict(lambda: defaultdict(set))   # country -> asn -> sites (无 AAAA 第三方主机)
    blk_hosts = defaultdict(lambda: defaultdict(set))
    with open(raw / "resources.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s = r["site"]; m = cls.get(s)
            if not m or m["class_dns"] == "loading_failure":
                continue
            h = r["resource_domain"]
            if h == m["home_host"] and s not in home:
                home[s] = (r["country"], r["resource_A"].split(";")[0], r["resource_AAAA"].split(";")[0])
            if r["first_party"] == "no" and not r["resource_AAAA"] and r["resource_A"]:
                asn = db.asn(r["resource_A"].split(";")[0])
                blk_sites[r["country"]][asn].add(s); blk_hosts[r["country"]][asn].add(h)

    # 每站 ASN
    per_site = []   # country, site, asn4, asn6, org4, org6, bucket6, bucket4
    for s, (c, ip4, ip6) in home.items():
        a4, a6 = db.asn(ip4), (db.asn(ip6) if ip6 else None)
        o4, o6 = db.org(a4), (db.org(a6) if ip6 else "")
        cc = CC_OF.get(c, "")
        per_site.append((c, s, a4, a6, o4, o6, bucket(o6, db.cc(a6), cc) if ip6 else "", bucket(o4, db.cc(a4), cc), bool(ip6)))

    # summary
    sum_rows = []; md = []
    md += [f"# 谁在提供各国的 IPv6：origin ASN 视角（{a.run}）", "",
           f"> `code/analysis/asn_report.py`；IP→ASN = RouteViews RIB {Path(a.ipasn).name}（最长前缀匹配 origin AS），"
           f"AS 名称/注册国 = asnames.json。每站取首页主机第一个 A / AAAA。分母 = 成功站（含 www 回退）。", "",
           "「本土」= AS 注册国 = 站点所属国；Cloudflare 单列；「其他全球 CDN·云」= " + " / ".join(o for o in ORG_MAP if o != "Cloudflare") +
           "；其余外来 AS 归「其他外来」。HHI = AAAA 站 origin ASN 的赫芬达尔指数（×10000，越大越集中）。", ""]
    md += ["## 1. 各国 AAAA 首页落在谁的 AS 上", "",
           "| 国家 | 成功站 | AAAA 站 | 本土 AS | Cloudflare | 其他全球 CDN·云 | 其他外来 | HHI | IPv4-only 站本土 AS 占比 | 本土 AS 上的站 AAAA 率 | 外来 AS 上的站 AAAA 率 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for c in countries + ["ALL"]:
        L = [x for x in per_site if c == "ALL" or x[0] == c]
        v6 = [x for x in L if x[8]]; v4 = [x for x in L if not x[8]]
        b6 = Counter(x[6] for x in v6); b4 = Counter(x[7] for x in v4)
        dom_all = [x for x in L if x[7] == "domestic"]; for_all = [x for x in L if x[7] != "domestic"]
        row = [c, len(L), len(v6), pct(b6["domestic"], len(v6)), pct(b6["cloudflare"], len(v6)),
               pct(b6["global_cdn_cloud"], len(v6)), pct(b6["other_foreign"], len(v6)), hhi(Counter(x[3] for x in v6)),
               pct(b4["domestic"], len(v4)),
               pct(sum(1 for x in dom_all if x[8]), len(dom_all)), pct(sum(1 for x in for_all if x[8]), len(for_all))]
        sum_rows.append(row); md.append("| " + " | ".join(str(v) for v in row) + " |")
    write_csv(out / "summary_by_country.csv",
              ["country", "measured", "aaaa_sites", "aaaa_domestic_pct", "aaaa_cloudflare_pct", "aaaa_global_cdn_cloud_pct",
               "aaaa_other_foreign_pct", "hhi_asn6", "v4only_domestic_pct", "aaaa_rate_on_domestic_as", "aaaa_rate_on_foreign_as"], sum_rows)
    md.append("")

    # providers
    prov_rows = []
    md += ["## 2. 各国 IPv6 提供者排名（AAAA 站的 origin ASN，前 %d）" % a.top, ""]
    for c in countries:
        v6 = [x for x in per_site if x[0] == c and x[8]]
        cnt = Counter((x[3], x[5]) for x in v6); cum = 0
        md += [f"### {c}（AAAA 站 {len(v6)}）", "", "| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |", "|---:|---|---|---|---:|---:|---:|"]
        for i, ((asn, org), n) in enumerate(cnt.most_common(), 1):
            cum += n
            prov_rows.append([c, asn, org, db.cc(asn), n, pct(n, len(v6)), pct(cum, len(v6))])
            if i <= a.top:
                md.append(f"| {i} | AS{asn} | {org} | {db.cc(asn)} | {n} | {pct(n, len(v6))}% | {pct(cum, len(v6))}% |")
        md.append("")
    write_csv(out / "ipv6_providers.csv", ["country", "asn", "org", "as_cc", "sites", "share_pct", "cum_pct"], prov_rows)

    # hosters × IPv6 rate
    host_rows = []
    md += ["## 3. 各国最大托管商（按首页 IPv4 origin ASN）与其 IPv6 开通率（前 %d）" % a.top, "",
           "回答「哪些托管了很多站的商家没开 IPv6」。AAAA 率 = 该 ASN 上的站里首页有 AAAA 的比例（AAAA 可能由另一 AS 提供，如 CF 前置）。", ""]
    for c in countries:
        L = [x for x in per_site if x[0] == c]
        cnt = Counter((x[2], x[4]) for x in L)
        md += [f"### {c}（成功站 {len(L)}）", "", "| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |", "|---:|---|---|---|---:|---:|---:|"]
        for i, ((asn, org), n) in enumerate(cnt.most_common(), 1):
            n6 = sum(1 for x in L if x[2] == asn and x[8])
            host_rows.append([c, asn, org, db.cc(asn), n, pct(n, len(L)), n6, pct(n6, n)])
            if i <= a.top:
                md.append(f"| {i} | AS{asn} | {org} | {db.cc(asn)} | {n} | {pct(n, len(L))}% | {pct(n6, n)}% |")
        md.append("")
    write_csv(out / "hosters_ipv6_rate.csv", ["country", "asn", "org", "as_cc", "sites", "share_pct", "sites_with_aaaa", "aaaa_rate_pct"], host_rows)

    # blockers by ASN
    blk_rows = []
    md += ["## 4. 依赖侧：无 AAAA 的第三方主机按 origin ASN 汇总（拖住的站数，前 %d）" % a.top, ""]
    for c in countries:
        tot = len([x for x in per_site if x[0] == c])
        items = sorted(blk_sites[c].items(), key=lambda kv: -len(kv[1]))
        md += [f"### {c}", "", "| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |", "|---:|---|---|---|---:|---:|---:|"]
        for i, (asn, sites) in enumerate(items, 1):
            blk_rows.append([c, asn, db.org(asn), db.cc(asn), len(blk_hosts[c][asn]), len(sites), pct(len(sites), tot)])
            if i <= a.top:
                md.append(f"| {i} | AS{asn} | {db.org(asn)} | {db.cc(asn)} | {len(blk_hosts[c][asn])} | {len(sites)} | {pct(len(sites), tot)}% |")
        md.append("")
    write_csv(out / "blockers_by_asn.csv", ["country", "asn", "org", "as_cc", "hosts_without_aaaa", "sites_affected", "share_of_measured_pct"], blk_rows)

    # per-site 明细（可复算）
    write_csv(out / "site_asn.csv", ["country", "site", "asn4", "asn6", "org4", "org6", "bucket6", "bucket4"],
              [list(x[:8]) for x in per_site])
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:20]))
    print("...\nwrote", out)


if __name__ == "__main__":
    main()
