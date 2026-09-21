#!/usr/bin/env python3
"""供需缺口（候选 #15）：网站侧 IPv6 vs 用户侧 IPv6 采用率，十国一张图。

网站侧 = 我们的 10 国日本轮（`classify.py` 的 summary_by_country.csv）：
  AAAA 率 = (dns_full + dns_partial) / measured   —— 首页有 AAAA 的成功站占比（论文口径 full+partial）
  full 率 = dns_full / measured；C 口径 full = fp_full / measured（仅第一方）
用户侧 = 三个公开来源的**中位数**（极差作误差线）：
  APNIC Labs v6economy 30 日平滑 IPv6-capable（取 --as-of 当天，默认 = 日本轮定稿日 2026-09-06）
  Google IPv6 Statistics 分国家 Native IPv6 %（数据文件 as-of 日期）
  Cloudflare Radar 人类流量 HTTP 请求 IPv6 占比（28 天窗口）
  取中位数的原因：单一来源在个别国家失真（APNIC 俄罗斯样本量 ~2k/日；Google 中国 7.9% / 俄罗斯 79.6% 为
  服务可达性伪影）。脚本对「APNIC 30 日样本 < 1M」与「三源极差 > 20pp」的国家打 flag，并给出剔除后的相关系数。
输出：
  results/supply_demand/<run>/supply_demand.csv、report.md
  figures/supply_demand_<run>.{pdf,png}   (a) 哑铃图：用户侧 vs 网站侧  (b) 散点：用户侧 × 网站侧 + y=x
用法：
  .venv/bin/python code/analysis/supply_demand.py \
      --run 2026-09-02_jp-conoha_sites_10x10000_cnfixed \
      --user-side data/external/user-side-ipv6-20260921 --as-of 2026-09-06
依赖：matplotlib（`.venv/bin/pip install matplotlib`）。
"""
import argparse
import csv
import datetime as dt
import statistics
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CC = {"JP": "Japan", "CN": "China", "KR": "Korea", "US": "USA", "DE": "Germany",
      "IN": "India", "FR": "France", "IT": "Italy", "GB": "UK", "RU": "Russia"}
LOW_SAMPLE_30D = 1_000_000     # APNIC 30 日累计样本阈值
DISAGREE_PP = 20.0             # 三源极差阈值（百分点）

# 配色：单色系两级（dataviz 参考调色板，ordinal 校验通过）
C_USER, C_SITE, C_RANGE, C_LINK = "#2a78d6", "#86b6ef", "#d9d8d3", "#c3c2b7"
C_TEXT, C_TEXT2, C_GRID, C_SURF = "#0b0b0b", "#52514e", "#e6e5e1", "#ffffff"


def read_csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pearson(x, y):
    n = len(x); mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    return sxy / (sxx * syy) ** 0.5 if sxx and syy else float("nan")


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def load_user_side(d, as_of):
    d = Path(d)
    apnic = {}
    daily = read_csv(d / "apnic_v6economy_daily.csv")
    as_of_d = dt.date.fromisoformat(as_of)
    lo = (as_of_d - dt.timedelta(days=29)).isoformat()
    for cc in CC:
        rows = [r for r in daily if r["cc"] == cc]
        at = [r for r in rows if r["date"] == as_of]
        if not at:
            raise SystemExit(f"APNIC: no row for {cc} on {as_of}")
        win = [r for r in rows if lo <= r["date"] <= as_of]
        apnic[cc] = {"capable_30d": float(at[0]["capable_pc_30d"]),
                     "preferred_30d": float(at[0]["preferred_pc_30d"]),
                     "samples_30d": sum(int(r["raw_seen"]) for r in win)}
    google = {r["cc"]: r for r in read_csv(d / "google_per_country.csv")}
    radar_p = d / "cloudflare_radar.csv"
    radar = {r["cc"]: r for r in read_csv(radar_p)} if radar_p.exists() else {}
    return apnic, google, radar


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="2026-09-02_jp-conoha_sites_10x10000_cnfixed")
    ap.add_argument("--user-side", default=str(REPO_ROOT / "data/external/user-side-ipv6-20260921"))
    ap.add_argument("--as-of", default="2026-09-06", help="APNIC 取值日期（默认 = 日本轮定稿日）")
    ap.add_argument("--no-fig", action="store_true")
    a = ap.parse_args()

    summ = {r["country"]: r for r in read_csv(REPO_ROOT / "results" / a.run / "summary_by_country.csv")}
    apnic, google, radar = load_user_side(a.user_side, a.as_of)

    rows = []
    for cc, country in CC.items():
        s = summ[country]; m = int(s["measured"])
        full, part = int(s["dns_full"]), int(s["dns_partial"])
        site_aaaa = 100 * (full + part) / m
        site_full = 100 * full / m
        site_cfull = 100 * int(s["fp_full"]) / m
        site_bfull = 100 * int(s["content_full"]) / m
        src = {"apnic": apnic[cc]["capable_30d"]}
        if cc in google:
            src["google"] = float(google[cc]["native_ipv6_pct"])
        if cc in radar:
            src["radar"] = float(radar[cc]["ipv6_pct"])
        vals = list(src.values())
        user = statistics.median(vals)
        flags = []
        if apnic[cc]["samples_30d"] < LOW_SAMPLE_30D:
            flags.append("apnic_low_sample")
        if max(vals) - min(vals) > DISAGREE_PP:
            flags.append("sources_disagree")
        rows.append({
            "cc": cc, "country": country,
            "user_apnic_capable_30d": f"{src['apnic']:.1f}",
            "user_apnic_preferred_30d": f"{apnic[cc]['preferred_30d']:.1f}",
            "user_apnic_samples_30d": apnic[cc]["samples_30d"],
            "user_google_native": f"{src.get('google', float('nan')):.1f}",
            "user_radar_ipv6_share": f"{src.get('radar', float('nan')):.1f}",
            "user_median": f"{user:.1f}", "user_min": f"{min(vals):.1f}", "user_max": f"{max(vals):.1f}",
            "n_sources": len(vals), "flags": ";".join(flags),
            "measured_sites": m,
            "site_aaaa": f"{site_aaaa:.1f}", "site_full": f"{site_full:.1f}",
            "site_full_content": f"{site_bfull:.1f}", "site_full_firstparty": f"{site_cfull:.1f}",
            "gap_pp": f"{user - site_aaaa:.1f}", "supply_demand_ratio": f"{site_aaaa / user:.2f}" if user else "",
            "_user": user, "_aaaa": site_aaaa, "_full": site_full, "_min": min(vals), "_max": max(vals), "_flags": flags,
        })
    rows.sort(key=lambda r: -r["_user"])

    out_dir = REPO_ROOT / "results/supply_demand" / a.run
    out_dir.mkdir(parents=True, exist_ok=True)
    pub = [k for k in rows[0] if not k.startswith("_")]
    with open(out_dir / "supply_demand.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=pub, extrasaction="ignore"); w.writeheader(); w.writerows(rows)

    # 相关
    def corr_block(sel):
        u = [r["_user"] for r in sel]; aa = [r["_aaaa"] for r in sel]; fu = [r["_full"] for r in sel]
        return {"n": len(sel), "pearson_aaaa": pearson(u, aa), "spearman_aaaa": spearman(u, aa),
                "pearson_full": pearson(u, fu), "spearman_full": spearman(u, fu)}
    c_all = corr_block(rows)
    clean = [r for r in rows if not r["_flags"]]
    c_clean = corr_block(clean)

    # 报告
    g_asof = next(iter(google.values()))["as_of"] if google else "—"
    r_range = next(iter(radar.values()))["date_range"] if radar else "—"
    L = []
    L.append(f"# 供需缺口：网站侧 IPv6 vs 用户侧 IPv6 采用率（{a.run}）\n")
    L.append(f"> 生成：`code/analysis/supply_demand.py --run {a.run} --as-of {a.as_of}`；"
             f"用户侧数据 `{Path(a.user_side).resolve().relative_to(REPO_ROOT)}/`（APNIC 30 日平滑取 {a.as_of}；"
             f"Google as-of {g_asof}；Cloudflare Radar 28 天窗口 {r_range}，人类流量）。\n")
    L.append("网站侧 = 首页有 AAAA 的成功站占比（论文口径 full+partial）；用户侧 = 三源中位数，[min, max] 为三源极差。"
             f"flag：`apnic_low_sample` = APNIC 30 日累计样本 < {LOW_SAMPLE_30D:,}；`sources_disagree` = 三源极差 > {DISAGREE_PP:.0f}pp。\n")
    L.append("| 国家 | APNIC capable | Google native | Radar 请求占比 | **用户侧（中位数）** [min, max] | 网站 AAAA | 网站 full | C 口径 full | **缺口 pp** | 供/需 | flag |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for r in rows:
        L.append(f"| {r['country']} | {r['user_apnic_capable_30d']} | {r['user_google_native']} | {r['user_radar_ipv6_share']} | "
                 f"**{r['user_median']}** [{r['user_min']}, {r['user_max']}] | {r['site_aaaa']} | {r['site_full']} | "
                 f"{r['site_full_firstparty']} | **{r['gap_pp']}** | {r['supply_demand_ratio']} | {r['flags']} |")
    L.append("")
    L.append("## 相关（n = 10 国）\n")
    L.append("| 样本 | n | 用户侧 × 网站 AAAA：Pearson r | Spearman ρ | 用户侧 × 网站 full：Pearson r | Spearman ρ |")
    L.append("|---|---:|---:|---:|---:|---:|")
    for name, c in (("全部", c_all), ("剔除 flag 国", c_clean)):
        L.append(f"| {name} | {c['n']} | {c['pearson_aaaa']:.2f} | {c['spearman_aaaa']:.2f} | {c['pearson_full']:.2f} | {c['spearman_full']:.2f} |")
    L.append("")
    L.append("## 读法\n")
    top_gap = max(rows, key=lambda r: r["_user"] - r["_aaaa"]); over = [r for r in rows if r["_aaaa"] > r["_user"]]
    low_ratio = min((r for r in rows if r["_user"]), key=lambda r: r["_aaaa"] / r["_user"])
    L.append(f"- 用户侧与网站侧只有中等程度的秩相关（AAAA：Spearman ρ = {c_all['spearman_aaaa']:.2f}，n = 10；"
             f"剔除 flag 国 {c_clean['spearman_aaaa']:.2f}，n = {c_clean['n']}），接入侧普及解释不了内容侧的国别差异。")
    L.append(f"- 供/需比最低：**{low_ratio['country']}**（{low_ratio['supply_demand_ratio']}：用户侧 {low_ratio['user_median']}% 的普及只换来 "
             f"{low_ratio['site_aaaa']}% 的头部网站 AAAA）。")
    L.append(f"- 缺口最大：**{top_gap['country']}**（用户侧 {top_gap['user_median']}% vs 网站 AAAA {top_gap['site_aaaa']}%，"
             f"缺口 {top_gap['gap_pp']} pp，供/需 {top_gap['supply_demand_ratio']}）。")
    if over:
        L.append("- 网站侧反超用户侧：" + "、".join(f"**{r['country']}**（{r['site_aaaa']}% > {r['user_median']}%）" for r in over) +
                 " —— 头部站点挂在全球 CDN 上，IPv6 供给不依赖本国接入网（对照 findings A12 代理式 IPv6）。")
    L.append("- 用户侧来源失真说明：APNIC 俄罗斯日样本约 2k（其他国家 0.4–5M），Google Ads 2022 年起不在俄投放；"
             "Google 分国家统计在中国（7.9%）与俄罗斯（79.6%）为服务可达性伪影（Google 在华被封、在俄流量经少数网络）。"
             "取三源中位数后这两国分别落到 Radar/APNIC 的值上；表中保留三源原值供核对。")
    L.append(f"- 图：`figures/supply_demand_{a.run}.pdf|png`（(a) 哑铃：每国用户侧 vs 网站侧；(b) 散点 + y=x）。")
    L.append("\n## 来源\n")
    L.append("- APNIC Labs, *IPv6 measurement* (v6economy time series) https://stats.labs.apnic.net/ipv6 — re-use with attribution permitted.")
    L.append("- Google, *IPv6 Statistics — Per-Country IPv6 adoption* https://www.google.com/intl/en/ipv6/statistics.html")
    L.append("- Cloudflare Radar, *Adoption & Usage — IPv4 vs. IPv6* https://radar.cloudflare.com/adoption-and-usage")
    (out_dir / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:20]))

    if a.no_fig:
        return
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": C_GRID, "axes.labelcolor": C_TEXT2,
                         "xtick.color": C_TEXT2, "ytick.color": C_TEXT2, "text.color": C_TEXT,
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.9), gridspec_kw={"width_ratios": [1.45, 1], "wspace": 0.28})
    fig.patch.set_facecolor(C_SURF)

    # (a) 哑铃
    n = len(rows); ys = list(range(n))[::-1]
    for y, r in zip(ys, rows):
        ax.plot([r["_min"], r["_max"]], [y, y], color=C_RANGE, lw=5, solid_capstyle="butt", zorder=1)
        ax.plot([r["_aaaa"], r["_user"]], [y, y], color=C_LINK, lw=1.4, zorder=2)
        ax.plot(r["_full"], y, marker="o", ms=5.5, mfc=C_SURF, mec=C_USER, mew=1.2, ls="", zorder=3)
        ax.plot(r["_aaaa"], y, marker="o", ms=8, mfc=C_SITE, mec=C_SURF, mew=1.5, ls="", zorder=4)
        ax.plot(r["_user"], y, marker="o", ms=8, mfc=C_USER, mec=C_SURF, mew=1.5, ls="", zorder=5)
        lo_v, hi_v = sorted([r["_aaaa"], r["_user"]])   # 左点标左、右点标右，避免两点靠近时标签互压
        bb = dict(boxstyle="round,pad=0.12", fc=C_SURF, ec="none", alpha=0.85)
        ax.text(hi_v + 2.2, y, f"{hi_v:.0f}", va="center", ha="left", fontsize=8, color=C_TEXT2, bbox=bb, zorder=6)
        if round(lo_v) != round(hi_v):   # 两值取整相同（如俄罗斯 7/7）只标一次
            ax.text(lo_v - 2.2, y, f"{lo_v:.0f}", va="center", ha="right", fontsize=8, color=C_TEXT2, bbox=bb, zorder=6)
        gap = r["_user"] - r["_aaaa"]
        ax.text(112, y, f"{gap:+.0f}", va="center", ha="right", fontsize=8, color=C_TEXT2)
    ax.text(112, n - 0.35, "gap (pp)", va="bottom", ha="right", fontsize=7.5, color=C_TEXT2)
    ax.set_yticks(ys); ax.set_yticklabels([r["country"] for r in rows], color=C_TEXT)
    ax.set_xlim(-6, 114); ax.set_ylim(-0.7, n - 0.3)
    ax.set_xticks(range(0, 101, 20)); ax.set_xlabel("share of users / of top-10k sites (%)")
    ax.grid(axis="x", color=C_GRID, lw=0.6); ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0)
    handles = [
        Line2D([], [], marker="o", ms=8, mfc=C_USER, mec=C_SURF, mew=1.5, ls="", label="users with IPv6 (median of APNIC / Google / Radar)"),
        Line2D([], [], color=C_RANGE, lw=5, label="range across the three user-side sources"),
        Line2D([], [], marker="o", ms=8, mfc=C_SITE, mec=C_SURF, mew=1.5, ls="", label="sites with AAAA on home page (full + partial)"),
        Line2D([], [], marker="o", ms=5.5, mfc=C_SURF, mec=C_USER, mew=1.2, ls="", label="sites IPv6-full (all dependencies)"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, frameon=False, fontsize=7.5,
              handlelength=1.6, labelcolor=C_TEXT2, columnspacing=1.6)
    ax.set_title("(a) Demand vs supply, per country", loc="left", fontsize=10, color=C_TEXT)

    # (b) 散点
    bx.plot([0, 100], [0, 100], color=C_LINK, lw=1, ls=(0, (4, 3)), zorder=1)
    bx.text(40, 41.5, "sites = users", fontsize=7.5, color=C_TEXT2, rotation=45, transform_rotates_text=True,
            rotation_mode="anchor", ha="left", va="bottom")
    off = {"US": (7, -4, "left"), "FR": (7, -3, "left"), "DE": (7, -6, "left"), "GB": (7, 3, "left"), "IN": (-7, 7, "right"),
           "JP": (7, -4, "left"), "CN": (7, 3, "left"), "KR": (7, 3, "left"), "IT": (7, 3, "left"), "RU": (7, 3, "left")}
    for r in rows:
        bx.plot(r["_user"], r["_aaaa"], marker="o", ms=7.5, mfc=C_USER, mec=C_SURF, mew=1.5, ls="", zorder=3)
        dx, dy, ha = off.get(r["cc"], (7, 3, "left"))
        bx.annotate(r["country"], (r["_user"], r["_aaaa"]), xytext=(dx, dy), textcoords="offset points",
                    fontsize=8, color=C_TEXT, ha=ha, va="center")
    bx.set_xlim(0, 100); bx.set_ylim(0, 60)
    bx.set_xlabel("users with IPv6 (%)"); bx.set_ylabel("top-10k sites with AAAA (%)")
    bx.grid(color=C_GRID, lw=0.6); bx.set_axisbelow(True)
    for sp in ("top", "right"):
        bx.spines[sp].set_visible(False)
    bx.text(0.02, 0.97, f"Spearman ρ = {c_all['spearman_aaaa']:.2f}, Pearson r = {c_all['pearson_aaaa']:.2f} (n = {c_all['n']})",
            transform=bx.transAxes, fontsize=7.5, color=C_TEXT2, va="top")
    bx.set_title("(b) Users' IPv6 vs sites' IPv6", loc="left", fontsize=10, color=C_TEXT)

    fig_dir = REPO_ROOT / "figures"; fig_dir.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(fig_dir / f"supply_demand_{a.run}.{ext}", dpi=220, bbox_inches="tight", facecolor=C_SURF)
    print("figure:", fig_dir / f"supply_demand_{a.run}.png")


if __name__ == "__main__":
    main()
