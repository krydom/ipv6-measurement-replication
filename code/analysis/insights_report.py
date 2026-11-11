#!/usr/bin/env python3
"""解释性分析：把已有结果按「机制」拆开，回答「为什么会这样」。

背景：导师 2026-11 对课程报告的反馈——数字很多，但停留在描述层面，缺「为什么」和「这对 IPv6 普及意味着什么」。
本脚本不做新测量，只把现有的站点级结果重新组织成能检验机制的形式（findings A26–A30）。

输入（均为已入库或本机已有的文件）
  data/processed/<run>/site_classification.csv       classify.py 输出
  results/asn/<run>/site_asn.csv                     asn_report.py 输出（每站首页 IPv4 / IPv6 的 origin AS、组织、bucket）
  results/structure/<run>/cloudflare_by_country.csv  structure_report.py §1
  results/supply_demand/<run>/supply_demand.csv      supply_demand.py
  data/raw/<run>/resources.csv                       §4（apex 的 A / AAAA）与 §7（阻塞集合）；--skip-raw 可跳过这两节
  data/external/routeviews-<date>/                   仅 §4（apex IPv4 → origin AS，pyasn）
  results/longitudinal/trajectories.csv + results/asn/<fixed-run>/site_asn.csv   仅 §5（固定队列轨迹 × 2026 托管方）
  data/{processed,raw}/<tranco-run>/                 仅 §7（Tranco 新队列的同一检验；本机 raw 为 http 补测前的版本）
输出 results/insights/<run>/report.md + 各节 CSV

各节
  1 托管方 vs 国家    站点级「首页有无 AAAA」的方差：国家解释多少、托管方解释多少（η²）；同一托管方在十国的 AAAA 率
  2 Kitagawa 分解     各国 AAAA 率与十国合并值之差 = 托管构成效应 + 组内就绪度效应
  3 最弱环模型        正常加载（主文档 2xx）的页面上 P(full | 首页有 AAAA，n 个主机) = q^(n-1)；页面复杂度解释各国 full/AAAA 比
  4 apex 陷阱的来源   apex 有 A 无 AAAA 的站：apex 与落地主机是否在同一组织的网络上；按落地主机托管方的陷阱率
  5 固定队列的流动    2025-07 → 2026-08 新获得 / 失去首页 AAAA 的站，2026 年在谁的网络上
  6 供需              用户侧采用率与网站侧各成分（Cloudflare 份额、非 Cloudflare 站 AAAA 率、本土 AS 上的 AAAA 率）的秩相关
  7 反事实的稳健性    「修一个主机名 full +N 个点」里有多少是 Cloudflare 挑战页（数据中心爬虫被拦，主文档 403）；只看 2xx 页面的贪心排序
用法
  .venv/bin/python code/analysis/insights_report.py [--run <十国轮>] [--fixed-run <固定队列轮>] [--tranco-run <新队列轮>] [--skip-raw]
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
COUNTRIES = ["Japan", "China", "Korea", "USA", "Germany", "India", "France", "Italy", "UK", "Russia"]
US_CLOUDS = {"Amazon", "Google", "Microsoft", "Akamai", "Fastly"}       # 与国别无关的美系云 / CDN（Cloudflare 单列）
GROUPS = ["Cloudflare", "US clouds/CDNs", "Domestic", "Other foreign"]
# 跨国出现的大托管方（asn4）：看「同一托管方在不同国家」的 AAAA 率
PROVIDERS = [("13335", "Cloudflare AS13335"), ("209242", "Cloudflare AS209242"), ("16509", "Amazon AS16509"),
             ("14618", "Amazon AS14618"), ("396982", "Google Cloud AS396982"), ("8075", "Microsoft AS8075"),
             ("20940", "Akamai AS20940"), ("54113", "Fastly AS54113"), ("14061", "DigitalOcean AS14061"),
             ("16276", "OVH AS16276"), ("24940", "Hetzner AS24940"), ("47583", "Hostinger AS47583")]
BINS = [(1, 1), (2, 5), (6, 10), (11, 20), (21, 50), (51, 10 ** 9)]


def pct(x, nd=1):
    return "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:.{nd}f}%"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out + [""]


def eta2(y, keys):
    """η² = 组间平方和 / 总平方和；同时给出按组数校正后的值。"""
    df = pd.DataFrame({"y": y, "g": keys})
    grand = df.y.mean()
    g = df.groupby("g").y.agg(["mean", "size"])
    r2 = float((g["size"] * (g["mean"] - grand) ** 2).sum() / ((df.y - grand) ** 2).sum())
    return r2, 1 - (1 - r2) * (len(df) - 1) / (len(df) - len(g)), len(g)


def r2_additive(y, a, b):
    """两组哑变量的加性 OLS（a 全部水平 + b 去掉一个水平）的 R²。"""
    X = np.hstack([pd.get_dummies(a, dtype=float).values, pd.get_dummies(b, dtype=float).values[:, 1:]])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return float(1 - ((y - X @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def hosting_group(row):
    if row.bucket4 == "cloudflare":
        return "Cloudflare"
    if row.org4 in US_CLOUDS:
        return "US clouds/CDNs"
    return "Domestic" if row.bucket4 == "domestic" else "Other foreign"


def fit_q(k, full):
    """最弱环：P(full) = q^k，k = 首页主机之外的主机数。一维网格上的极大似然。"""
    qs = np.arange(0.5, 0.9996, 0.0005)
    kf, kp = k[full].sum(), k[~full]
    kp = kp[kp > 0]
    ll = [kf * np.log(q) + np.log1p(-np.power(q, kp)).sum() for q in qs]
    return float(qs[int(np.argmax(ll))])


CHALLENGE = "hagen.challenges.cloudflare.com"


def scan_resources(run, cls):
    """一遍扫 resources.csv：partial 站的阻塞集合（规则同 classify.py / structure_report.py：无 AAAA 的主机，
    不计重定向跳）+ 首页有 AAAA 的站的首页行（apex 的 A / AAAA、落地主机的 A）。"""
    home, klass = dict(zip(cls.site, cls.home_host)), dict(zip(cls.site, cls.class_dns))
    hosts, homerow = defaultdict(dict), {}
    with open(REPO_ROOT / "data/raw" / run / "resources.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s = r["site"]
            k = klass.get(s)
            if k not in ("full", "partial"):
                continue
            h = r["resource_domain"]
            if h == home[s] and s not in homerow:
                homerow[s] = (r["country"], r["initial_A"], r["initial_AAAA"], r["resource_A"])
            if k == "partial" and h not in hosts[s]:
                hosts[s][h] = (r["resource_type"], r["http_status"], bool(r["resource_AAAA"]))
    blockers = {s: {h for h, (t, st, v6) in hs.items()
                    if not v6 and not (h != home[s] and t == "document" and str(st).startswith("3"))} for s, hs in hosts.items()}
    return blockers, homerow


def greedy(blockers, kmax=100):
    """每步「修复」能让最多站立刻升 full 的主机（该主机是唯一剩余阻塞者的站数；并列看拖累站数）。同 structure_report.py。"""
    bl = {s: set(b) for s, b in blockers.items() if b}
    steps, flipped = [], 0
    for k in range(1, kmax + 1):
        drag = Counter(h for b in bl.values() for h in b)
        if not drag:
            break
        sole = Counter(next(iter(b)) for b in bl.values() if len(b) == 1)
        h = max(drag, key=lambda x: (sole[x], drag[x]))
        for s in [s for s, b in bl.items() if h in b]:
            bl[s].discard(h)
            if not bl[s]:
                flipped += 1
                del bl[s]
        steps.append((k, h, drag[h], flipped))
    return steps


def counterfactual_section(key, label, cls, blockers):
    """§7：挑战页在反事实里的份量；全部页面 vs 只看 2xx 页面的贪心排序。"""
    ok2 = set(cls.site[cls.main_status.str.startswith("2", na=False)])
    status = dict(zip(cls.site, cls.main_status.fillna("")))
    nh = dict(zip(cls.site, cls.n_hosts.astype(int)))
    n_all, n_2xx = len(cls), len(ok2)
    full_all = int((cls.class_dns == "full").sum())
    full_2xx = int(((cls.class_dns == "full") & cls.site.isin(ok2)).sum())
    part_all = int((cls.class_dns == "partial").sum())
    sole = [s for s, b in blockers.items() if b == {CHALLENGE}]
    has = [s for s, b in blockers.items() if CHALLENGE in b]
    sole_4xx = sum(1 for s in sole if status[s].startswith("4"))
    sole_3h = sum(1 for s in sole if nh[s] == 3)
    b2 = {s: b for s, b in blockers.items() if s in ok2}
    st_all, st_2xx = greedy(blockers), greedy(b2)
    at = lambda st, k: next((x for x in st if x[0] == k), st[-1])
    nb_all = np.array([len(b) for b in blockers.values() if b])
    nb_2xx = np.array([len(b) for b in b2.values() if b])
    md = [f"### {label}", "",
          f"成功站 {n_all:,}（full {pct(full_all / n_all)}），其中主文档 2xx 的 {n_2xx:,}（full {pct(full_2xx / n_2xx)}）。"
          f"partial 站 {part_all:,}（本机 raw 覆盖 {len(blockers):,}）。", "",
          f"- `{CHALLENGE}` 是阻塞者的 partial 站 {len(has):,}；是**唯一**阻塞者的 {len(sole):,}（占 partial 站 {pct(len(sole) / part_all)}、占成功站 {pct(len(sole) / n_all)}）。"
          f"这 {len(sole):,} 个站里 **{pct(sole_4xx / len(sole))}** 的主文档是 4xx（Cloudflare 给数据中心爬虫的挑战页），{pct(sole_3h / len(sole))} 恰好只加载 3 个主机"
          "（站点自己 + challenges.cloudflare.com + 这个主机）；主文档 2xx 的只有 "
          f"{sum(1 for s in sole if s in ok2):,} 个。",
          f"- partial 站只有 1 个阻塞者的比例：全部页面 {pct((nb_all == 1).mean())}，2xx 页面 {pct((nb_2xx == 1).mean())}；"
          f"≥6 个：{pct((nb_all >= 6).mean())} / {pct((nb_2xx >= 6).mean())}；中位数 {np.median(nb_all):.0f} / {np.median(nb_2xx):.0f}。", ""]
    rows = []
    for k in (1, 2, 3, 5, 10, 20, 50, 100):
        x, z = at(st_all, k), at(st_2xx, k)
        rows.append([k, x[1], f"{x[3]:,}", pct((full_all + x[3]) / n_all), z[1], f"{z[3]:,}", pct((full_2xx + z[3]) / n_2xx)])
    md += table(["修复主机数 k", "全部页面：第 k 个主机", "累计升 full", "full 率", "2xx 页面：第 k 个主机", "累计升 full", "full 率"], rows)
    pk = cls[cls.class_dns == "partial"]
    kinds = lambda d: " / ".join(pct((d.partial_kind == x).mean()) for x in ("functional", "decorative", "unknown"))
    md += [f"- partial 严重程度（functional / decorative / unknown）：全部页面 {kinds(pk)}；2xx 页面 {kinds(pk[pk.site.isin(ok2)])}；"
           f"去掉「唯一阻塞者是挑战主机」的站后 {kinds(pk[~pk.site.isin(set(sole))])}。", ""]
    rec = [key, n_all, n_2xx, full_all, full_2xx, round(100 * full_all / n_all, 2), round(100 * full_2xx / n_2xx, 2), part_all, len(has), len(sole),
           round(100 * sole_4xx / len(sole), 1), round(100 * sole_3h / len(sole), 1)]
    for k in (1, 10, 100):
        rec += [at(st_all, k)[3], round(100 * (full_all + at(st_all, k)[3]) / n_all, 2), at(st_2xx, k)[3], round(100 * (full_2xx + at(st_2xx, k)[3]) / n_2xx, 2)]
    rec += [at(st_2xx, 1)[1], round(100 * (nb_all == 1).mean(), 1), round(100 * (nb_2xx == 1).mean(), 1)]
    return md, rec, st_2xx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="2026-09-02_jp-conoha_sites_10x10000_cnfixed")
    ap.add_argument("--fixed-run", default="2026-08-28_jp-conoha_tranco100k-20241016")
    ap.add_argument("--ipasn", default=str(REPO_ROOT / "data/external/routeviews-20260904/ipasn46_20260904.dat"))
    ap.add_argument("--asnames", default=str(REPO_ROOT / "data/external/routeviews-20260904/asnames.json"))
    ap.add_argument("--tranco-run", default="2026-08-31_jp-conoha_tranco100k-20260827")
    ap.add_argument("--skip-raw", action="store_true")
    a = ap.parse_args()
    out = REPO_ROOT / "results/insights" / a.run
    out.mkdir(parents=True, exist_ok=True)

    cls = pd.read_csv(REPO_ROOT / "data/processed" / a.run / "site_classification.csv", dtype=str)
    cls = cls[cls.class_dns != "loading_failure"].copy()
    cls["aaaa"] = (cls.home_AAAA == "yes").astype(float)
    cls["n"] = cls.n_hosts.astype(int).clip(lower=1)
    asn = pd.read_csv(REPO_ROOT / "results/asn" / a.run / "site_asn.csv", dtype=str).fillna("")
    d = cls.merge(asn, on=["country", "site"], how="inner")
    d["group"] = d.apply(hosting_group, axis=1)
    y = d.aaaa.values
    md = [f"# 解释性分析：为什么各国 IPv6 采用率不同 — {a.run}", "",
          "> `code/analysis/insights_report.py`；不做新测量，只重排现有站点级结果。"
          f"分母 = 成功加载且有 IPv4 origin AS 的站（{len(d):,}；全部成功站 {len(cls):,}）。", "",
          "托管分组（按首页主机 IPv4 的 origin AS，与国别无关的统一口径）：**Cloudflare**；**US clouds/CDNs** = Amazon / Google / "
          "Microsoft / Akamai / Fastly；**Domestic** = AS 注册国 = 站点所属国（且不属于前两类）；**Other foreign** = 其余。"
          "注意这与 `results/asn/` 的 bucket4 略有不同：那里美国站上的 Amazon 等算「本土」，这里统一算 US clouds/CDNs。", ""]

    # ---------- 1 托管方 vs 国家 ----------
    big = d.asn4.map(d.asn4.value_counts()) >= 30
    as_key = np.where(big, d.asn4, "small")
    rows = []
    for name, key in [("国家（10）", d.country), ("托管分组（4）", d.group), ("results/asn 的 bucket4（4）", d.bucket4),
                      ("origin AS（≥30 站的 AS 各自一组，其余合并）", pd.Series(as_key)),
                      ("国家 × 托管分组（40 格）", d.country + "|" + d.group),
                      ("国家 × origin AS", d.country + "|" + pd.Series(as_key, index=d.index))]:
        r2, adj, k = eta2(y, key.values)
        rows.append([name, k, f"{100 * r2:.1f}%", f"{100 * adj:.1f}%"])
    r_add = r2_additive(y, d.country, d.group)
    r_c, r_g = eta2(y, d.country.values)[0], eta2(y, d.group.values)[0]
    rows.append(["国家 + 托管分组（加性）", 13, f"{100 * r_add:.1f}%", ""])
    md += ["## 1. 站点有没有 AAAA：国家解释多少，托管方解释多少", "",
           "y = 首页主机有 AAAA（0/1）。η² = 该分组的组间方差占总方差的比例。"] + table(["分组", "组数", "η²", "校正后"], rows)
    md += [f"- 只知道国家：解释 **{100 * r_c:.1f}%**；只知道托管分组：**{100 * r_g:.1f}%**（{r_g / r_c:.1f} 倍）。",
           f"- 在托管分组之上再加国家，只多解释 {100 * (r_add - r_g):.1f} 个百分点；在国家之上再加托管分组，多解释 {100 * (r_add - r_c):.1f} 个百分点。", ""]
    write = lambda name, df: df.to_csv(out / name, index=False)
    write("variance_explained.csv", pd.DataFrame(rows, columns=["grouping", "k", "eta2", "eta2_adj"]))

    rows, recs = [], []
    for g in GROUPS:
        sub = d[d.group == g]
        cells = [g, f"{len(sub):,}", pct(len(sub) / len(d)), pct(sub.aaaa.mean())]
        rates = []
        for c in COUNTRIES:
            s = sub[sub.country == c]
            share = len(s) / (d.country == c).sum()
            rate = s.aaaa.mean() if len(s) else float("nan")
            rates.append(rate)
            cells.append(f"{100 * share:.0f} / {100 * rate:.0f}")
            recs.append([c, g, len(s), round(100 * share, 1), round(100 * rate, 1)])
        cells.append(f"{100 * np.nanmin(rates):.1f}–{100 * np.nanmax(rates):.1f}")
        rows.append(cells)
    md += ["各国「该组站点份额 % / 该组 AAAA 率 %」："] + table(["托管分组", "站数", "份额", "AAAA 率"] + COUNTRIES + ["AAAA 率范围"], rows)
    write("group_by_country.csv", pd.DataFrame(recs, columns=["country", "group", "sites", "share_pct", "aaaa_pct"]))

    rows, recs = [], []
    for asn4, label in PROVIDERS:
        sub = d[d.asn4 == asn4]
        cells, rates = [label, f"{len(sub):,}", pct(sub.aaaa.mean())], []
        for c in COUNTRIES:
            s = sub[sub.country == c]
            if len(s) >= 50:
                rates.append(s.aaaa.mean())
                cells.append(f"{100 * s.aaaa.mean():.0f}")
            else:
                cells.append("·")
            recs.append([label, c, len(s), round(100 * s.aaaa.mean(), 1) if len(s) else ""])
        cells.append(f"{100 * min(rates):.0f}–{100 * max(rates):.0f}（{len(rates)} 国）" if rates else "")
        rows.append(cells)
    md += ["同一托管方在各国的 AAAA 率 %（该国 ≥50 站才列出，· = 不足）："] + table(["托管方", "站数", "合并"] + COUNTRIES + ["范围"], rows)
    write("provider_by_country.csv", pd.DataFrame(recs, columns=["provider", "country", "sites", "aaaa_pct"]))

    # ---------- 2 Kitagawa ----------
    pool_s = d.group.value_counts(normalize=True)
    pool_r = d.groupby("group").aaaa.mean()
    pool = d.aaaa.mean()
    rows, recs = [], []
    for c in COUNTRIES:
        sub = d[d.country == c]
        s = sub.group.value_counts(normalize=True).reindex(GROUPS).fillna(0)
        r = sub.groupby("group").aaaa.mean().reindex(GROUPS)
        r = r.fillna(pool_r)                                   # 该国没有站的组：就绪度差记 0
        mix = {g: (s[g] - pool_s[g]) * (r[g] + pool_r[g]) / 2 for g in GROUPS}
        rate = {g: (r[g] - pool_r[g]) * (s[g] + pool_s[g]) / 2 for g in GROUPS}
        gap = sub.aaaa.mean() - pool
        assert abs(sum(mix.values()) + sum(rate.values()) - gap) < 1e-9
        top = max(GROUPS, key=lambda g: abs(mix[g] + rate[g]))
        rows.append([c, pct(sub.aaaa.mean()), f"{100 * gap:+.1f}", f"{100 * sum(mix.values()):+.1f}", f"{100 * sum(rate.values()):+.1f}"]
                    + [f"{100 * mix[g]:+.1f} / {100 * rate[g]:+.1f}" for g in GROUPS])
        recs.append([c, round(100 * sub.aaaa.mean(), 2), round(100 * gap, 2), round(100 * sum(mix.values()), 2),
                     round(100 * sum(rate.values()), 2)] + [round(100 * mix[g], 2) for g in GROUPS] + [round(100 * rate[g], 2) for g in GROUPS])
    md += ["## 2. 各国 AAAA 率与十国合并值的差从哪来（Kitagawa 分解）", "",
           f"十国合并 AAAA 率 {pct(pool)}。差 = **构成效应**（站点托管在哪：Σ(s_c − s̄)·(r_c + r̄)/2）+ **就绪度效应**"
           "（同一类托管方在该国的 AAAA 率高低：Σ(r_c − r̄)·(s_c + s̄)/2），两项恰好相加等于差。各组列为「构成 / 就绪度」，单位百分点。"]
    md += table(["国家", "AAAA 率", "与合并值之差", "构成效应", "就绪度效应"] + GROUPS, rows)
    kg = pd.DataFrame(recs).iloc[:, 2:5].astype(float)
    kg.columns = ["gap", "mix", "rate"]
    vg, vm, vr = kg.gap.var(ddof=0), kg.mix.var(ddof=0), kg.rate.var(ddof=0)
    md += [f"- 十国之间：差的方差 {vg:.1f}（标准差 {vg ** 0.5:.1f} 个百分点）= 构成效应的方差 {vm:.1f}（**{100 * vm / vg:.0f}%**）+ 就绪度效应的方差 {vr:.1f}"
           f"（{100 * vr / vg:.0f}%）+ 2×协方差 {vg - vm - vr:.1f}（{100 * (vg - vm - vr) / vg:.0f}%）。", ""]
    write("kitagawa.csv", pd.DataFrame(recs, columns=["country", "aaaa_pct", "gap_pp", "mix_pp", "rate_pp"]
                                       + [f"mix_{g}" for g in GROUPS] + [f"rate_{g}" for g in GROUPS]))

    # ---------- 3 最弱环 ----------
    ok2 = cls.main_status.str.startswith("2", na=False)
    c2 = cls[ok2]
    v6 = c2[c2.aaaa == 1]
    k, full = (v6.n.values - 1), (v6.class_dns == "full").values
    q = fit_q(k, full)
    rows = []
    for lo, hi in BINS:
        m = ((v6.n >= lo) & (v6.n <= hi)).values
        rows.append([f"{lo}" if lo == hi else (f"{lo}+" if hi > 10 ** 6 else f"{lo}–{hi}"), f"{m.sum():,}",
                     pct(full[m].mean()), pct(np.power(q, k[m]).mean())])
    exact = v6.groupby("n").apply(lambda g: (g.class_dns == "full").mean(), include_groups=False)
    med_partial = int(v6[v6.class_dns == "partial"].n.median())
    need = lambda n, p=0.5: p ** (1 / (n - 1))
    allv6 = cls[cls.aaaa == 1]
    md += ["## 3. full 为什么这么少：最弱环模型（只用主文档 2xx 的页面）", "",
           f"成功站里主文档 2xx 的有 {len(c2):,}（{pct(len(c2) / len(cls))}）；其余是 4xx/5xx/无状态码的软失败页，其中 Cloudflare 挑战页恰好加载 3 个主机且必为 partial"
           f"（全部页面里 n = 3 的 AAAA 站 full 率只有 {pct((allv6[allv6.n == 3].class_dns == 'full').mean())}，2xx 页面里是 {pct(exact.get(3))}，见 §7），所以拟合只用 2xx 页面。",
           f"对 2xx 且首页有 AAAA 的 {len(v6):,} 个站拟合 P(full) = q^(n−1)（n = 页面加载的不同主机数；首页主机之外每个主机独立地以概率 q 有 AAAA）。"
           f"极大似然 **q = {q:.3f}**：每多加载一个主机，full 的概率乘以 {q:.2f}。"]
    md += table(["主机数 n", "AAAA 站数", "实测 P(full | AAAA)", "模型"], rows)
    md += ["按确切主机数的实测值：" + "、".join(f"n={n} {pct(exact.get(n))}" for n in (2, 3, 5, 10, 15, 20, 25)) + "。",
           f"- partial 站主机数中位数 {med_partial}：这样的页面 full 的概率是 q^{med_partial - 1} = {pct(q ** (med_partial - 1))}；要到一半，q 需达到 **{need(med_partial):.3f}**，"
           f"即「主机没有 AAAA」的比例要从 {100 * (1 - q):.1f}% 降到 {100 * (1 - need(med_partial)):.1f}%。", ""]
    rows, recs = [], []
    for c in COUNTRIES + ["ALL"]:
        allc = c2 if c == "ALL" else c2[c2.country == c]
        vc = v6 if c == "ALL" else v6[v6.country == c]
        kc, fc = vc.n.values - 1, (vc.class_dns == "full").values
        aaaa, obs, fac = len(vc) / len(allc), fc.mean(), np.power(q, kc).mean()
        rows.append([c, pct(aaaa), pct(fc.sum() / len(allc)), int(np.median(vc.n)), pct(obs), pct(fac), f"{obs / fac:.2f}", f"{fit_q(kc, fc):.3f}"])
        recs.append([c, round(100 * aaaa, 2), round(100 * fc.sum() / len(allc), 2), int(np.median(vc.n)), round(100 * obs, 2), round(100 * fac, 2),
                     round(obs / fac, 3), round(fit_q(kc, fc), 4)])
    wl = pd.DataFrame(recs, columns=["country", "aaaa_pct_2xx", "full_pct_2xx", "median_hosts_aaaa_sites", "full_share_of_aaaa_pct",
                                     "predicted_from_complexity_pct", "ratio_obs_pred", "q_country"])
    r_c = float(np.corrcoef(wl.full_share_of_aaaa_pct[:-1], wl.predicted_from_complexity_pct[:-1])[0, 1])
    md += ["各国（2xx 页面）：AAAA 站里 full 的比例，实测 vs 只由页面复杂度预测（E[q^(n−1)]，q 用十国合并值）。比值 >1 表示该国页面依赖的主机比平均更 IPv6 化。"]
    md += table(["国家", "AAAA 率", "full 率", "AAAA 站主机数中位", "AAAA 站中 full 占比", "复杂度预测", "实测 / 预测", "该国自己的 q"], rows)
    md += [f"- 十国之间「AAAA 站中 full 占比」与复杂度预测值的 Pearson r = **{r_c:.2f}**（r² = {r_c ** 2:.2f}）：这个比例的国别差异大半来自页面加载多少主机。", ""]
    write("weakest_link.csv", wl)
    write("full_by_hosts_2xx.csv", exact.rename("p_full_given_aaaa").reset_index())

    # ---------- 4 apex 陷阱 ----------
    if not a.skip_raw:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from asn_report import ASDB
        db = ASDB(a.ipasn, a.asnames)
        blockers, homerow = scan_resources(a.run, cls)
        klass = dict(zip(cls.site, cls.class_dns))
        home = dict(zip(cls.site, cls.home_host))
        org_of = lambda ips: db.org(db.asn(ips.split(";")[0])) if ips else ""
        ax = pd.DataFrame([(s, c, klass[s], bool(ia), bool(i6), home[s] == s, org_of(ia), org_of(ha) or "(no A)", ia.startswith("23.227.38."))
                           for s, (c, ia, i6, ha) in homerow.items()],
                          columns=["site", "country", "class_dns", "apex_a", "apex_aaaa", "lands_on_apex", "apex_org", "home_org", "shopify_apex"])
        ax["trap"] = ax.apex_a & ~ax.apex_aaaa
        ax["noaddr"] = ~ax.apex_a & ~ax.apex_aaaa
        ax["split"] = ax.trap & (ax.apex_org != ax.home_org)
        top_orgs = [o for o, _ in Counter(ax.home_org).most_common(9)]
        ax["home_grp"] = np.where(ax.home_org.isin(top_orgs), ax.home_org, "(other)")
        rows = []
        for g in top_orgs + ["(other)", "ALL"]:
            sub = ax if g == "ALL" else ax[ax.home_grp == g]
            t = sub[sub.trap]
            rows.append([g, f"{len(sub):,}", pct(sub.lands_on_apex.mean()), pct(sub.trap.mean()), pct(sub.noaddr.mean()),
                         pct(len(t) / ax.trap.sum()), pct(t.split.mean()) if len(t) else ""])
        md += ["## 4. apex 陷阱从哪来", "",
               f"首页有 AAAA 的 {len(ax):,} 个站（full + partial）。陷阱 = apex 有 A 无 AAAA（{int(ax.trap.sum()):,} 站，{pct(ax.trap.mean())}）。"
               "「apex 与落地主机不同组织」= 陷阱站里 apex 的 IPv4 与落地主机的 IPv4 落在不同组织的 AS 上（apex 没有跟着 www 一起迁到 CDN）。"]
        md += table(["落地主机所在组织", "AAAA 站", "直接落在 apex", "陷阱率", "apex 无地址", "占全部陷阱站", "陷阱站中 apex 与落地主机不同组织"], rows)
        t = ax[ax.trap]
        md += [f"- 陷阱站中 **{pct(t.split.mean())}** 的 apex 与落地主机在不同组织的网络上；apex 所在组织 top-10："
               + "、".join(f"{o} {n}" for o, n in Counter(t.apex_org).most_common(10)) + "。",
               f"- apex 的 A 记录指向 Shopify 文档给出的固定地址段（23.227.38.0/24）的陷阱站 {int(t.shopify_apex.sum()):,} 个（占陷阱站 {pct(t.shopify_apex.mean())}）；"
               f"全部 AAAA 站里 apex 指向该地址段的 {int(ax.shopify_apex.sum()):,} 个，其中 {pct(ax[ax.shopify_apex].trap.mean())} 是陷阱。", ""]
        rows = []
        for c in COUNTRIES:
            sub = ax[ax.country == c]
            cf, non = sub[sub.home_org == "Cloudflare"], sub[sub.home_org != "Cloudflare"]
            rows.append([c, pct(sub.trap.mean()), pct(cf.trap.mean()), pct(non.trap.mean()), pct(len(non) / len(sub))])
        md += table(["国家", "陷阱率（AAAA 站）", "落地在 Cloudflare", "落地在其他网络", "AAAA 站中非 Cloudflare 占比"], rows)
        write("apex_trap_by_provider.csv", ax.groupby("home_grp").agg(sites=("site", "size"), trap=("trap", "sum"), noaddr=("noaddr", "sum"),
                                                                       split=("split", "sum"), lands_on_apex=("lands_on_apex", "sum")).reset_index())

    # ---------- 5 固定队列的流动 ----------
    tr = pd.read_csv(REPO_ROOT / "results/longitudinal/trajectories.csv", dtype=str)
    fa = pd.read_csv(REPO_ROOT / "results/asn" / a.fixed_run / "site_asn.csv", dtype=str).fillna("")
    t = tr.merge(fa[["site", "org4", "bucket4"]], on="site", how="inner")
    was, now = t["2025-07-23"], t["2026-08"]
    ok = was.isin(["v4only", "partial", "full"]) & now.isin(["v4only", "partial", "full"])
    t = t[ok].copy()
    was6, now6 = t["2025-07-23"] != "v4only", t["2026-08"] != "v4only"
    flows = [("新获得 AAAA（v4only → partial/full）", ~was6 & now6), ("失去 AAAA（partial/full → v4only）", was6 & ~now6),
             ("一直有 AAAA", was6 & now6), ("一直 IPv4-only", ~was6 & ~now6), ("全部", was6 | ~was6)]
    orgs = ["Cloudflare", "Amazon", "Akamai", "Fastly", "Google", "Microsoft"]
    rows, recs = [], []
    for name, m in flows:
        sub = t[m]
        shares = [(sub.org4 == o).mean() for o in orgs]
        rows.append([name, f"{len(sub):,}"] + [pct(x) for x in shares] + [pct(1 - sum(shares))])
        recs.append([name, len(sub)] + [round(100 * x, 1) for x in shares] + [round(100 * (1 - sum(shares)), 1)])
    md += ["## 5. 固定队列：13 个月里新开 / 关掉 IPv6 的站，2026 年在谁的网络上", "",
           f"Tranco 固定队列中 2025-07（原论文第三轮）与 2026-08（我们）都成功、且 2026 年有 IPv4 origin AS 的 {len(t):,} 个站。"
           "托管方 = 2026-08 首页主机 IPv4 的 origin AS 所属组织（没有 2025 年的托管方数据，所以只能看终点）。"]
    md += table(["流动", "站数"] + orgs + ["其他"], rows)
    write("fixed_cohort_flows.csv", pd.DataFrame(recs, columns=["flow", "sites"] + orgs + ["other"]))

    # ---------- 6 供需 ----------
    sd = pd.read_csv(REPO_ROOT / "results/supply_demand" / a.run / "supply_demand.csv").set_index("country")
    cf = pd.read_csv(REPO_ROOT / "results/structure" / a.run / "cloudflare_by_country.csv").set_index("country")
    asum = pd.read_csv(REPO_ROOT / "results/asn" / a.run / "summary_by_country.csv").set_index("country")
    x = pd.DataFrame({"user": sd.user_median, "site_aaaa": sd.site_aaaa,
                      "cf_share": 100 * cf.cf_sites / cf.measured, "cf_aaaa": 100 * cf.cf_aaaa / cf.cf_sites,
                      "noncf_aaaa": 100 * cf.noncf_aaaa / (cf.measured - cf.cf_sites),
                      "domestic_as_aaaa": asum.aaaa_rate_on_domestic_as}).loc[COUNTRIES]
    tot_cf, tot_n = cf.cf_sites.sum(), cf.measured.sum()
    s_pool, r_pool = tot_cf / tot_n, cf.noncf_aaaa.sum() / (tot_n - tot_cf)
    x["aaaa_if_pooled_cf_share"] = 100 * s_pool * x.cf_aaaa / 100 + (1 - s_pool) * x.noncf_aaaa
    x["aaaa_if_pooled_noncf_rate"] = x.cf_share / 100 * x.cf_aaaa + (1 - x.cf_share / 100) * 100 * r_pool
    rho = x[["user", "site_aaaa", "cf_share", "cf_aaaa", "noncf_aaaa", "domestic_as_aaaa"]].corr(method="spearman")
    md += ["## 6. 用户侧采用率与网站侧各成分", "",
           "网站 AAAA 率 = Cloudflare 前置份额 × 其 AAAA 率 + 非 Cloudflare 份额 × 其 AAAA 率（`results/structure/` 口径：按 Cloudflare 公布网段）。"
           f"十国合并：Cloudflare 前置 {pct(s_pool)}，非 Cloudflare 站 AAAA 率 {pct(r_pool)}。"]
    md += table(["国家", "用户侧", "网站 AAAA", "CF 前置份额", "CF 站 AAAA", "非 CF 站 AAAA", "本土 AS 上 AAAA", "若 CF 份额取合并值", "若非 CF 站 AAAA 率取合并值"],
                [[c] + [f"{v:.1f}" for v in x.loc[c]] for c in COUNTRIES])
    md += ["Spearman ρ（n = 10，仅作描述）："] + table([""] + list(rho.columns), [[i] + [f"{v:+.2f}" for v in rho.loc[i]] for i in rho.index])
    sd_obs = x.site_aaaa.std(ddof=0)
    md += [f"- 十国网站 AAAA 率的标准差 {sd_obs:.1f} 个百分点；把各国 Cloudflare 份额换成合并值后为 {x.aaaa_if_pooled_cf_share.std(ddof=0):.1f}，"
           f"把各国非 Cloudflare 站 AAAA 率换成合并值后为 {x.aaaa_if_pooled_noncf_rate.std(ddof=0):.1f}。", ""]
    write("supply_demand_components.csv", x.reset_index())
    write("spearman.csv", rho.reset_index())

    # ---------- 7 反事实的稳健性 ----------
    if not a.skip_raw:
        md += ["## 7. 反事实的稳健性：最大的单一阻塞者是 Cloudflare 的挑战页", "",
               "`results/structure/` 的贪心反事实里，修复一个主机名就让 full 率大幅上升。这里检查这些站实际加载到的是什么页面，并只在主文档 2xx 的页面上重做同一贪心。", ""]
        recs = []
        m7, rec, st2 = counterfactual_section("ten_countries", f"十国榜（{a.run}）", cls, blockers)
        md += m7
        recs.append(rec)
        steps_out = [["ten_countries", k, h, d, fl] for k, h, d, fl in st2]
        tcls = pd.read_csv(REPO_ROOT / "data/processed" / a.tranco_run / "site_classification.csv", dtype=str)
        tcls = tcls[tcls.class_dns != "loading_failure"].copy()
        tb, _ = scan_resources(a.tranco_run, tcls)
        m7, rec, st2 = counterfactual_section("tranco_2026", f"Tranco 新队列（{a.tranco_run}）", tcls, tb)
        md += m7
        recs.append(rec)
        steps_out += [["tranco_2026", k, h, d, fl] for k, h, d, fl in st2]
        cols = ["run", "loaded", "loaded_2xx", "full_n", "full_2xx_n", "full_pct", "full_pct_2xx", "partial", "challenge_blocker_sites", "challenge_sole_blocker_sites",
                "sole_4xx_pct", "sole_3hosts_pct"]
        for k in (1, 10, 100):
            cols += [f"flips_all_k{k}", f"full_all_k{k}", f"flips_2xx_k{k}", f"full_2xx_k{k}"]
        write("counterfactual_2xx.csv", pd.DataFrame(recs, columns=cols + ["top_host_2xx", "single_blocker_pct_all", "single_blocker_pct_2xx"]))
        write("counterfactual_2xx_greedy.csv", pd.DataFrame(steps_out, columns=["run", "k", "host", "drag_sites", "cumulative_flipped"]))

    (out / "report.md").write_text("\n".join(md), encoding="utf-8")
    print(f"wrote {out}/report.md")


if __name__ == "__main__":
    main()
