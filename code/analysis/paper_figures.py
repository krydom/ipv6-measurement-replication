#!/usr/bin/env python3
"""Paper figures for docs/paper/draft-{A,B,C}.md — all from CSVs under results/ (no raw data needed).

Usage:  .venv/bin/python code/analysis/paper_figures.py [--only name,name]

Outputs figures/paper_<name>.{pdf,png}:
  trajectory        balanced-panel four-point full/partial/v4only (Draft A Fig. 2)
  country_scopes    ten countries: AAAA composition + full under scopes A/B/C (A Fig. 3)
  counterfactual    cumulative full vs hosts fixed, Tranco fresh + ten countries: all loaded pages vs 2xx pages only
                    (the first step on all pages is Cloudflare's bot-challenge page; needs results/insights/)
  hosting           AAAA rate by hosting network, one dot per country + each country's gap split into hosting mix
                    and readiness (results/insights/, insights_report.py)
  deps_vs_class     full rate and home-AAAA rate by dependency-count bin (B Fig. 4)
  aaaa_by_class     AAAA rate of third-party dependencies by category (A Fig. 5)
  optout            Cloudflare-fronted sites with IPv6 switched off, per country (B Fig. 3)
  ipv6only          IPv6-only client experiment: main-document load, per-country, resource failures (A Fig. 7 / C Fig. 4)
  funnel            per-country readiness funnel: resolvable → AAAA → reachable → full → apex OK (C Fig. 1)
  apex_trap         full/partial sites whose apex has A but no AAAA (C Fig. 5)
  web_vs_mx         home-page AAAA vs MX AAAA per country (C Fig. 6)
"""
import argparse
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

REPO = Path(__file__).resolve().parents[2]
RES = REPO / "results"
FIG = REPO / "figures"
RUN10 = "2026-09-02_jp-conoha_sites_10x10000_cnfixed"
RUNTR = "2026-08-31_jp-conoha_tranco100k-20260827"
RUNV6 = "2026-09-19_jp-conoha-v6only_v6only-sample"

# palette (dataviz reference instance; categorical validated 2026-09-22): fixed slot order
C1, C2, C3, C4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"   # blue, orange, aqua, yellow
B_DARK, B_MID, B_LIGHT = "#2a78d6", "#86b6ef", "#d9d8d3"       # sequential blue + neutral
TEXT, TEXT2, GRID, SURF, LINK = "#0b0b0b", "#52514e", "#e6e5e1", "#ffffff", "#c3c2b7"

plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2,
                     "xtick.color": TEXT2, "ytick.color": TEXT2, "text.color": TEXT,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "ps.fonttype": 42})


def save(fig, name):
    FIG.mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIG / f"paper_{name}.{ext}", dpi=220, bbox_inches="tight", facecolor=SURF)
    plt.close(fig)
    print("wrote", f"figures/paper_{name}.pdf|png")


def tidy(ax, xgrid=True, ygrid=False):
    ax.set_facecolor(SURF)
    if xgrid: ax.grid(axis="x", color=GRID, lw=0.6)
    if ygrid: ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def summary(run):
    d = pd.read_csv(RES / run / "summary_by_country.csv")
    return d[~d["country"].isin(["TOTAL", "ALL"])].reset_index(drop=True)


# ---------------------------------------------------------------- 1 trajectory
def fig_trajectory():
    d = pd.read_csv(RES / "longitudinal/trajectories.csv")
    cols = ["2024-11-15", "2025-04-15", "2025-07-23", "2026-08"]
    ok = {"full", "partial", "v4only"}
    panel = d[d[cols].isin(ok).all(axis=1)]
    n = len(panel)
    shares = pd.DataFrame({c: panel[c].value_counts(normalize=True) * 100 for c in cols}).T[["v4only", "partial", "full"]]
    fig, ax = plt.subplots(figsize=(5.6, 3.6)); fig.patch.set_facecolor(SURF)
    x = range(len(cols)); labels = ["2024-11", "2025-04", "2025-07", "2026-08"]
    bottom = [0] * len(cols)
    for key, col, name in [("v4only", B_LIGHT, "IPv4-only"), ("partial", B_MID, "partial"), ("full", B_DARK, "full")]:
        vals = shares[key].values
        ax.bar(x, vals, bottom=bottom, color=col, width=0.62, edgecolor=SURF, linewidth=2)
        for xi, (b, v) in enumerate(zip(bottom, vals)):
            ax.text(xi, b + v / 2, f"{v:.1f}", ha="center", va="center", fontsize=8,
                    color=SURF if key != "v4only" else TEXT2)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_xticks(list(x)); ax.set_xticklabels(labels)
    ax.set_ylim(0, 100); ax.set_ylabel("share of panel sites (%)")
    ax.axvline(2.5, color=LINK, lw=0.8, ls=(0, (4, 3)))
    ax.text(1.0, 101.5, "Thottungal Valapu & Heidemann rounds", ha="center", va="bottom", fontsize=7.5, color=TEXT2)
    ax.text(3.0, 101.5, "ours", ha="center", va="bottom", fontsize=7.5, color=TEXT2)
    tidy(ax, xgrid=False, ygrid=True)
    ax.legend(handles=[Patch(color=B_DARK, label="full"), Patch(color=B_MID, label="partial"), Patch(color=B_LIGHT, label="IPv4-only")],
              loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3, frameon=False, fontsize=8, labelcolor=TEXT2)
    ax.set_title(f"Balanced panel: {n:,} Tranco sites that loaded in all four rounds", loc="left", fontsize=9.5, pad=18)
    save(fig, "trajectory")


# ---------------------------------------------------------------- 2 country scopes
def fig_country_scopes():
    d = summary(RUN10)
    d["aaaa"] = (d.dns_full + d.dns_partial) / d.measured * 100
    d["A"] = d.dns_full / d.measured * 100
    d["B"] = d.content_full / d.measured * 100
    d["Bu"] = d.content_full_upper / d.measured * 100
    d["C"] = d.fp_full / d.measured * 100
    d["partial"] = d.dns_partial / d.measured * 100
    d = d.sort_values("aaaa").reset_index(drop=True)
    y = range(len(d))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"wspace": 0.32}); fig.patch.set_facecolor(SURF)
    ax.barh(y, d.A, color=B_DARK, height=0.6, edgecolor=SURF, linewidth=2)
    ax.barh(y, d.partial, left=d.A, color=B_MID, height=0.6, edgecolor=SURF, linewidth=2)
    for yi, r in d.iterrows():
        ax.text(r.aaaa + 0.8, yi, f"{r.aaaa:.1f}", va="center", fontsize=8, color=TEXT2)
        ax.text(r.A / 2, yi, f"{r.A:.1f}", va="center", ha="center", fontsize=7.5, color=SURF)
    ax.set_yticks(list(y)); ax.set_yticklabels(d.country, color=TEXT)
    ax.set_xlim(0, 52); ax.set_xlabel("share of successfully loaded sites (%)")
    ax.legend(handles=[Patch(color=B_DARK, label="full"), Patch(color=B_MID, label="partial")], loc="lower right",
              frameon=False, fontsize=8, labelcolor=TEXT2)
    ax.set_title("(a) Home page has AAAA: full vs partial", loc="left", fontsize=9.5)
    tidy(ax)

    for yi, r in d.iterrows():
        bx.plot([r.A, r.C], [yi, yi], color=LINK, lw=1.2, zorder=1)
        bx.plot([r.B, r.Bu], [yi, yi], color=C2, lw=4, alpha=0.35, solid_capstyle="butt", zorder=1)
    bx.scatter(d.A, y, color=C1, s=38, zorder=3, edgecolor=SURF, linewidth=1)
    bx.scatter(d.B, y, color=C2, s=38, zorder=3, edgecolor=SURF, linewidth=1)
    bx.scatter(d.C, y, color=C3, s=38, zorder=3, edgecolor=SURF, linewidth=1)
    for yi, r in d.iterrows():
        bx.text(r.C + 1.0, yi, f"{r.C:.0f}", va="center", fontsize=7.5, color=TEXT2)
        bx.text(r.A - 1.0, yi, f"{r.A:.0f}", va="center", ha="right", fontsize=7.5, color=TEXT2)
    bx.set_yticks(list(y)); bx.set_yticklabels(d.country, color=TEXT)
    bx.set_xlim(0, 46); bx.set_xlabel("IPv6-full rate (%)")
    bx.legend(handles=[Line2D([], [], marker="o", color=C1, ls="", label="A: all resources (paper scope)"),
                       Line2D([], [], marker="o", color=C2, ls="", label="B: content only (band = lower–upper)"),
                       Line2D([], [], marker="o", color=C3, ls="", label="C: first party only")],
              loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False, fontsize=7.5, labelcolor=TEXT2)
    bx.set_title("(b) Full under three scopes", loc="left", fontsize=9.5)
    tidy(bx)
    save(fig, "country_scopes")


# ---------------------------------------------------------------- 3 counterfactual
INS = RES / "insights" / RUN10
CC = {"Japan": "JP", "China": "CN", "Korea": "KR", "USA": "US", "Germany": "DE", "India": "IN", "France": "FR",
      "Italy": "IT", "UK": "UK", "Russia": "RU"}


def fig_counterfactual():
    base2 = pd.read_csv(INS / "counterfactual_2xx.csv").set_index("run")
    g2 = pd.read_csv(INS / "counterfactual_2xx_greedy.csv")

    def curve_all(run):
        g = pd.read_csv(RES / "structure" / run / "counterfactual_greedy.csv"); g = g[g.scope == "ALL"]
        s = summary(run); base, meas = s.dns_full.sum(), s.measured.sum()
        return [0] + g.k.tolist(), [base / meas * 100] + ((base + g.cumulative_flipped) / meas * 100).tolist(), g.iloc[0].host

    def curve_2xx(key):
        b, g = base2.loc[key], g2[g2.run == key]
        return ([0] + g.k.tolist(), [b.full_2xx_n / b.loaded_2xx * 100] + ((b.full_2xx_n + g.cumulative_flipped) / b.loaded_2xx * 100).tolist(),
                g.iloc[0].host)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True, gridspec_kw={"wspace": 0.1}); fig.patch.set_facecolor(SURF)
    series = [(RUNTR, "tranco_2026", C1, "Tranco top-100k (2026-08)"), (RUN10, "ten_countries", C2, "ten national top-10k lists")]
    for ax, which in zip(axes, ("all", "2xx")):
        for run, key, col, name in series:
            k, y, first = curve_all(run) if which == "all" else curve_2xx(key)
            ax.plot(k, y, color=col, lw=2, label=name)
            ax.scatter([0, 1], [y[0], y[1]], color=col, s=30, zorder=3, edgecolor=SURF)
            ax.text(-1.5, y[0], f"{y[0]:.1f}", va="center", ha="right", fontsize=7.5, color=TEXT2)
            ax.text(101, y[-1], f"{y[-1]:.1f}", va="center", ha="left", fontsize=7.5, color=TEXT2)
            if which == "all":
                ax.text(1.8, y[1] - 0.15, f"{y[1]:.1f}  after {first}\n(Cloudflare's bot-challenge page)", va="top", fontsize=7.5, color=TEXT2)
            else:
                ax.text(2.5, y[1] - 0.9, f"{y[1]:.1f}  after {first}", va="top", fontsize=7.5, color=TEXT2)
        ax.set_xlim(-9, 109); ax.set_ylim(5, 27)
        ax.set_xlabel("IPv4-only hostnames given an AAAA record, greedy order")
        tidy(ax, xgrid=False, ygrid=True)
    axes[0].set_ylabel("IPv6-full rate (%)")
    axes[1].legend(loc="upper right", frameon=False, fontsize=8, labelcolor=TEXT2)
    axes[0].set_title("(a) All loaded pages", loc="left", fontsize=9.5)
    axes[1].set_title("(b) Only pages whose main document returned 2xx", loc="left", fontsize=9.5)
    save(fig, "counterfactual")


# ---------------------------------------------------------------- 3b hosting vs country
def fig_hosting():
    g = pd.read_csv(INS / "group_by_country.csv")
    kg = pd.read_csv(INS / "kitagawa.csv").sort_values("gap_pp").reset_index(drop=True)
    groups = ["Cloudflare", "US clouds/CDNs", "Domestic", "Other foreign"]
    names = {"Cloudflare": "Cloudflare", "US clouds/CDNs": "Amazon, Google, Microsoft,\nAkamai, Fastly",
             "Domestic": "Networks registered in\nthe site's own country", "Other foreign": "Other foreign networks"}
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 3.9), gridspec_kw={"width_ratios": [1.2, 1], "wspace": 0.5}); fig.patch.set_facecolor(SURF)
    tot = g.sites.sum()
    for i, grp in enumerate(groups):
        d = g[(g.group == grp) & (g.sites >= 100)]
        y = len(groups) - 1 - i
        pooled = (g[g.group == grp].aaaa_pct * g[g.group == grp].sites).sum() / g[g.group == grp].sites.sum()
        ax.hlines(y, d.aaaa_pct.min(), d.aaaa_pct.max(), color=GRID, lw=4, zorder=1)
        ax.scatter(d.aaaa_pct, [y] * len(d), s=46, color=C1, edgecolor=SURF, linewidth=1.2, zorder=3)
        ax.vlines(pooled, y - 0.2, y + 0.2, color=TEXT, lw=1.4, zorder=4)
        ax.text(pooled, y - 0.27, f"all ten {pooled:.0f}", ha="center", va="top", fontsize=7.5, color=TEXT2)
        lo, hi = d.loc[d.aaaa_pct.idxmin()], d.loc[d.aaaa_pct.idxmax()]
        ax.text(lo.aaaa_pct - 1.5, y + 0.02, f"{CC[lo.country]} {lo.aaaa_pct:.0f}", ha="right", va="center", fontsize=7.5, color=TEXT2)
        ax.text(hi.aaaa_pct + 1.5, y + 0.02, f"{CC[hi.country]} {hi.aaaa_pct:.0f}", ha="left", va="center", fontsize=7.5, color=TEXT2)
        jp = d[d.country == "Japan"]
        if len(jp) and jp.index[0] not in (lo.name, hi.name):
            ax.annotate("JP", (jp.aaaa_pct.iloc[0], y), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=7.5, color=TEXT2)
        names[grp] += f"\n({g[g.group == grp].sites.sum() / tot * 100:.0f}% of sites)"
    ax.set_yticks(range(len(groups))); ax.set_yticklabels([names[x] for x in reversed(groups)], color=TEXT, fontsize=8)
    ax.set_xlim(-8, 100); ax.set_ylim(-0.75, len(groups) - 0.45)
    ax.set_xlabel("sites with a home-page AAAA record (%)")
    ax.set_title("(a) AAAA rate by the network a site is hosted on; one dot per country", loc="left", fontsize=9.5)
    tidy(ax)

    y = range(len(kg)); h = 0.36
    bx.barh([i + h / 2 for i in y], kg.mix_pp, height=h, color=C1, edgecolor=SURF, label="hosting mix: where the sites are hosted")
    bx.barh([i - h / 2 for i in y], kg.rate_pp, height=h, color=C2, edgecolor=SURF, label="readiness: AAAA rate on the same kind of network")
    bx.vlines(0, -0.6, len(kg) - 0.4, color=TEXT2, lw=0.8, zorder=2)
    for i, r in kg.iterrows():
        bx.text(21.5, i, f"{r.gap_pp:+.1f}", va="center", ha="right", fontsize=7.5, color=TEXT2)
    bx.text(21.5, len(kg) - 0.4, "total", va="bottom", ha="right", fontsize=7.5, color=TEXT2)
    bx.set_yticks(list(y)); bx.set_yticklabels(kg.country, color=TEXT)
    bx.set_xlim(-21, 22); bx.set_ylim(-2.7, len(kg) + 0.35)
    bx.set_xlabel("percentage points relative to the ten-country AAAA rate")
    bx.legend(loc="lower left", frameon=False, fontsize=7.5, labelcolor=TEXT2, handlelength=1.2, borderaxespad=0.1)
    bx.set_title("(b) Each country's gap to the ten-country rate, split in two", loc="left", fontsize=9.5)
    tidy(bx)
    save(fig, "hosting")


# ---------------------------------------------------------------- 4 deps vs class
def fig_deps_vs_class():
    fig, ax = plt.subplots(figsize=(5.8, 3.6)); fig.patch.set_facecolor(SURF)
    for run, col, name in [(RUNTR, C1, "Tranco"), (RUN10, C2, "ten countries")]:
        d = pd.read_csv(RES / "structure" / run / "deps_vs_class.csv")
        x = range(len(d)); full = d.full / d.sites * 100; aaaa = d.home_aaaa / d.sites * 100
        ax.plot(x, full, color=col, lw=2, marker="o", markersize=5, markeredgecolor=SURF, label=f"full — {name}")
        ax.plot(x, aaaa, color=col, lw=1.4, ls=(0, (4, 2)), marker="o", markersize=4, markerfacecolor=SURF, label=f"home AAAA — {name}")
        for xi, v in zip(x, full):
            ax.text(xi, v - 2.6 if run == RUN10 else v + 1.6, f"{v:.1f}", ha="center", fontsize=7, color=TEXT2)
        ax.set_xticks(list(x)); ax.set_xticklabels([b.replace("–", "–") for b in d.n_hosts_bin])
    ax.set_xlabel("distinct hostnames loaded by the site"); ax.set_ylabel("share of sites (%)")
    ax.set_ylim(-3, 60)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), frameon=False, fontsize=7.5, labelcolor=TEXT2, ncol=2)
    ax.set_title("Home-page AAAA is flat; full decays with page complexity", loc="left", fontsize=9.5)
    tidy(ax, xgrid=False, ygrid=True)
    save(fig, "deps_vs_class")


# ---------------------------------------------------------------- 5 AAAA by class
def fig_aaaa_by_class():
    pretty = {"ads_tracking": "ads & tracking", "security": "security / bot challenge", "other": "other",
              "social": "social", "cdn_hosting": "CDN & hosting", "media_fonts": "media & fonts",
              "analytics": "analytics", "search_portal": "search / portal", "uncategorized": "uncategorised"}
    tr = pd.read_csv(RES / "dependencies" / f"{RUNTR}_reach_by_class.csv").set_index("class")
    tc = pd.read_csv(RES / "dependencies" / f"{RUN10}_reach_by_class.csv").set_index("class")
    order = tr.aaaa_rate.sort_values().index.tolist()
    fig, ax = plt.subplots(figsize=(5.8, 3.8)); fig.patch.set_facecolor(SURF)
    y = range(len(order)); h = 0.36
    ax.barh([i + h / 2 for i in y], tr.loc[order, "aaaa_rate"] * 100, height=h, color=C1, edgecolor=SURF, label="Tranco (2026-08)")
    ax.barh([i - h / 2 for i in y], tc.loc[order, "aaaa_rate"] * 100, height=h, color=C2, edgecolor=SURF, label="ten countries")
    for i, c in enumerate(order):
        ax.text(tr.loc[c, "aaaa_rate"] * 100 + 0.8, i + h / 2, f"{tr.loc[c, 'aaaa_rate']*100:.0f}", va="center", fontsize=7.5, color=TEXT2)
        ax.text(tc.loc[c, "aaaa_rate"] * 100 + 0.8, i - h / 2, f"{tc.loc[c, 'aaaa_rate']*100:.0f}", va="center", fontsize=7.5, color=TEXT2)
    ax.set_yticks(list(y)); ax.set_yticklabels([pretty.get(c, c) for c in order], color=TEXT)
    ax.set_xlim(0, 100); ax.set_xlabel("dependency host×site pairs with an AAAA record (%)")
    ax.legend(loc="lower right", frameon=False, fontsize=8, labelcolor=TEXT2)
    ax.set_title("IPv6 readiness of third-party dependencies, by category", loc="left", fontsize=9.5)
    tidy(ax)
    save(fig, "aaaa_by_class")


# ---------------------------------------------------------------- 6 opt-out
def fig_optout():
    d = pd.read_csv(RES / "structure" / RUN10 / "cloudflare_by_country.csv")
    d["optout"] = (1 - d.cf_aaaa / d.cf_sites) * 100
    d["cf_share"] = d.cf_sites / d.measured * 100
    d = d.sort_values("optout").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(5.4, 3.6)); fig.patch.set_facecolor(SURF)
    y = range(len(d))
    ax.barh(y, d.optout, color=C2, height=0.6, edgecolor=SURF)
    for yi, r in d.iterrows():
        ax.text(r.optout + 0.4, yi, f"{r.optout:.1f}   (Cloudflare fronts {r.cf_share:.0f}% of sites)", va="center", fontsize=7.5, color=TEXT2)
    ax.set_yticks(list(y)); ax.set_yticklabels(d.country, color=TEXT)
    ax.set_xlim(0, 34); ax.set_xlabel("Cloudflare-fronted sites with no AAAA record (%)")
    ax.set_title("IPv6 switched off by the operator (Cloudflare defaults to on)", loc="left", fontsize=9.5)
    tidy(ax)
    save(fig, "optout")


# ---------------------------------------------------------------- 7 IPv6-only
def fig_ipv6only():
    s = pd.read_csv(RES / "ipv6only" / RUNV6 / "site_ipv6only.csv")
    s["loaded"] = s.v6only_loaded.eq("yes")
    fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(12, 3.7), gridspec_kw={"width_ratios": [1, 1.1, 1], "wspace": 0.42}); fig.patch.set_facecolor(SURF)
    # (a) main document load by dual-stack label × apex AAAA
    rows = []
    for cls in ["full", "partial", "ipv4_only"]:
        sub = s[s.class_dns == cls]
        rows.append((cls, "all", sub.loaded.mean() * 100, len(sub)))
        if cls != "ipv4_only":
            for ap in ["yes", "no"]:
                ss = sub[sub.apex_AAAA == ap]
                rows.append((cls, f"apex AAAA {ap}", ss.loaded.mean() * 100, len(ss)))
    labels = [f"{c} ({n:,})" if k == "all" else f"   {k} ({n:,})" for c, k, v, n in rows]
    vals = [v for _, _, v, _ in rows]
    cols = [B_DARK if k == "all" else B_MID for _, k, _, _ in rows]
    y = range(len(rows))[::-1]
    ax.barh(list(y), vals, color=cols, height=0.62, edgecolor=SURF)
    for yi, v in zip(y, vals):
        ax.text(v + 1.2, yi, f"{v:.1f}", va="center", fontsize=7.5, color=TEXT2)
    ax.set_yticks(list(y)); ax.set_yticklabels(labels, color=TEXT, fontsize=8)
    ax.set_xlim(0, 112); ax.set_xlabel("main document loads IPv6-only (%)")
    ax.set_title("(a) By dual-stack label", loc="left", fontsize=9.5)
    tidy(ax)
    # (b) per-country load rate of AAAA sites
    a = s[s.class_dns.isin(["full", "partial"])].groupby("country").loaded.mean().mul(100).sort_values()
    y = range(len(a))
    bx.barh(list(y), a.values, color=B_DARK, height=0.6, edgecolor=SURF)
    for yi, v in zip(y, a.values):
        bx.text(v + 1.0, yi, f"{v:.1f}", va="center", fontsize=7.5, color=TEXT2)
    bx.set_yticks(list(y)); bx.set_yticklabels(a.index, color=TEXT)
    bx.set_xlim(0, 105); bx.set_xlabel("AAAA sites that load IPv6-only (%)")
    bx.set_title("(b) By country", loc="left", fontsize=9.5)
    tidy(bx)
    # (c) resource failures among loaded partial sites
    g = pd.read_csv(RES / "ipv6only" / RUNV6 / "groups.csv").set_index("group")
    grp = ["partial", "partial/functional", "partial/decorative"]
    metrics = [("any_failed", "≥1 resource\nfails"), ("any_functional_failed", "≥1 functional\nresource fails"), ("text_ratio_lt_50", "visible text\n< 50%")]
    x = range(len(metrics)); w = 0.26
    for j, (gname, col) in enumerate(zip(grp, [C1, C2, C3])):
        vals = [g.loc[gname, m] / (g.loc[gname, "n_ratio"] if m == "text_ratio_lt_50" else g.loc[gname, "sites"]) * 100 for m, _ in metrics]
        cx.bar([xi + (j - 1) * w for xi in x], vals, width=w, color=col, edgecolor=SURF, label=gname.replace("partial/", "partial: "))
        for xi, v in zip(x, vals):
            cx.text(xi + (j - 1) * w, v + 1.5, f"{v:.0f}", ha="center", fontsize=7, color=TEXT2)
    cx.set_xticks(list(x)); cx.set_xticklabels([m for _, m in metrics], fontsize=7.5)
    cx.set_ylim(0, 112); cx.set_ylabel("share of loaded partial sites (%)")
    cx.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3, frameon=False, fontsize=7, labelcolor=TEXT2, columnspacing=1.0, handlelength=1.2)
    cx.set_title("(c) Partial: resources fail, text survives", loc="left", fontsize=9.5)
    tidy(cx, xgrid=False, ygrid=True)
    save(fig, "ipv6only")


# ---------------------------------------------------------------- 8 funnel
def fig_funnel():
    t = pd.read_csv(RES / "dns_readiness" / RUN10 / "three_layer_by_country.csv").set_index("country")
    s = summary(RUN10).set_index("country")
    a = pd.read_csv(RES / "structure" / RUN10 / "apex_trap.csv").set_index("country")
    t = t[~t.index.isin(["ALL", "TOTAL"])]
    m = t.measured
    stages = pd.DataFrame({
        "resolvable IPv6-only": (1 - t.apex_unresolvable / m) * 100,
        "home page has AAAA": t.home_aaaa / m * 100,
        "…and resolvable & reachable": (t.home_aaaa - t.home_aaaa_unresolvable - s.aaaa_but_unreachable.reindex(t.index)) / m * 100,
        "full (every host has AAAA)": s.dns_full.reindex(t.index) / m * 100,
        "…and apex has AAAA": (s.dns_full.reindex(t.index) - a.full_apex_a_only.reindex(t.index)) / m * 100,
    }).sort_values("home page has AAAA")
    ramp = ["#d9d8d3", "#a9c8f0", "#86b6ef", "#5596e2", "#2a78d6"]
    fig, ax = plt.subplots(figsize=(7.2, 4.2)); fig.patch.set_facecolor(SURF)
    y = range(len(stages))
    for yi, (c, r) in enumerate(stages.iterrows()):
        ax.plot([r.iloc[-1], r.iloc[0]], [yi, yi], color=LINK, lw=1.2, zorder=1)
        for j, (name, v) in enumerate(r.items()):
            ax.scatter(v, yi, color=ramp[j], s=46, zorder=3, edgecolor=SURF, linewidth=1)
        ax.text(r.iloc[0] + 1.5, yi, f"{r.iloc[0]:.0f}", va="center", fontsize=7.5, color=TEXT2)
        if r.iloc[-1] >= 6:
            ax.text(r.iloc[-1] - 1.5, yi, f"{r.iloc[-1]:.1f}", va="center", ha="right", fontsize=7.5, color=TEXT2)
        else:
            ax.text(r.iloc[-1], yi + 0.3, f"{r.iloc[-1]:.1f}", va="bottom", ha="center", fontsize=7.5, color=TEXT2)
    ax.set_yticks(list(y)); ax.set_yticklabels(stages.index, color=TEXT)
    ax.set_xlim(0, 100); ax.set_xlabel("share of successfully loaded sites (%)")
    ax.legend(handles=[Line2D([], [], marker="o", color=ramp[j], ls="", markersize=7, label=n) for j, n in enumerate(stages.columns)],
              loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=False, fontsize=7.5, labelcolor=TEXT2)
    ax.set_title("What an IPv6-only client can reach, layer by layer", loc="left", fontsize=9.5)
    tidy(ax)
    save(fig, "funnel")


# ---------------------------------------------------------------- 9 apex trap
def fig_apex_trap():
    a = pd.read_csv(RES / "structure" / RUN10 / "apex_trap.csv")
    a = a[~a.country.isin(["ALL", "TOTAL"])].copy()
    a["f"] = a.full_apex_a_only / a.full * 100; a["p"] = a.partial_apex_a_only / a.partial * 100
    a = a.sort_values("f").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(5.4, 3.8)); fig.patch.set_facecolor(SURF)
    y = range(len(a)); h = 0.36
    ax.barh([i + h / 2 for i in y], a.f, height=h, color=B_DARK, edgecolor=SURF, label="full sites")
    ax.barh([i - h / 2 for i in y], a.p, height=h, color=B_MID, edgecolor=SURF, label="partial sites")
    for i, r in a.iterrows():
        ax.text(r.f + 0.5, i + h / 2, f"{r.f:.1f}", va="center", fontsize=7.5, color=TEXT2)
        ax.text(r.p + 0.5, i - h / 2, f"{r.p:.1f}", va="center", fontsize=7.5, color=TEXT2)
    ax.set_yticks(list(y)); ax.set_yticklabels(a.country, color=TEXT)
    ax.set_xlim(0, 44); ax.set_xlabel("sites whose bare domain has an A record but no AAAA (%)")
    ax.legend(loc="lower right", frameon=False, fontsize=8, labelcolor=TEXT2)
    ax.set_title("The apex trap: IPv6-capable at www., unreachable at the address bar", loc="left", fontsize=9.5)
    tidy(ax)
    save(fig, "apex_trap")


# ---------------------------------------------------------------- 10 web vs MX
def fig_web_vs_mx():
    t = pd.read_csv(RES / "dns_readiness" / RUN10 / "three_layer_by_country.csv")
    t = t[~t.country.isin(["ALL", "TOTAL"])].copy()
    t["web"] = t.home_aaaa / t.measured * 100; t["mx"] = t.mx_aaaa / t.has_mx * 100
    t = t.sort_values("web").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(5.6, 3.8)); fig.patch.set_facecolor(SURF)
    y = range(len(t))
    for yi, r in t.iterrows():
        ax.plot([r.web, r.mx], [yi, yi], color=LINK, lw=1.4, zorder=1)
        ax.text(max(r.web, r.mx) + 1.2, yi, f"{r.mx - r.web:+.0f}", va="center", fontsize=7.5, color=TEXT2)
    ax.scatter(t.web, y, color=C1, s=40, zorder=3, edgecolor=SURF, label="home page has AAAA")
    ax.scatter(t.mx, y, color=C2, s=40, zorder=3, edgecolor=SURF, label="MX host has AAAA (of domains with MX)")
    ax.set_yticks(list(y)); ax.set_yticklabels(t.country, color=TEXT)
    ax.set_xlim(0, 75); ax.set_xlabel("share of domains (%)")
    ax.text(74, len(t) - 0.4, "MX − web (pp)", ha="right", fontsize=7.5, color=TEXT2)
    ax.legend(loc="upper left", frameon=False, fontsize=8, labelcolor=TEXT2)
    ax.set_title("Email is more IPv6-ready than the web", loc="left", fontsize=9.5)
    tidy(ax)
    save(fig, "web_vs_mx")


FIGS = {"trajectory": fig_trajectory, "country_scopes": fig_country_scopes, "counterfactual": fig_counterfactual,
        "hosting": fig_hosting,
        "deps_vs_class": fig_deps_vs_class, "aaaa_by_class": fig_aaaa_by_class, "optout": fig_optout,
        "ipv6only": fig_ipv6only, "funnel": fig_funnel, "apex_trap": fig_apex_trap, "web_vs_mx": fig_web_vs_mx}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only", default="")
    a = ap.parse_args()
    names = [n for n in a.only.split(",") if n] or list(FIGS)
    for n in names:
        FIGS[n]()
