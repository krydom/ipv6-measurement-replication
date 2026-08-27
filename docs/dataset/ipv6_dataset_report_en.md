# Multi-Country Partial IPv6 Readiness Measurement: Dataset Construction Report

**Version**: v1.0 (2026-08-27) | **Owner**: A (dataset / literature) | **Status**: dataset construction complete; measurement (B) ready to start

> This document is written to be self-contained for collaborators who have not followed the earlier
> discussions. It covers what we built, the results we have so far, and the rationale behind every
> design decision. All referenced files are listed at the end; the entire pipeline is reproducible.

---

## 1. Project positioning (one paragraph)

We reproduce the website IPv6-readiness measurement methodology of **Thottungal Valapu & Heidemann,
"Towards a Non-Binary View of IPv6 Adoption" (ACM IMC 2025)** and extend it along three dimensions:
we replace the measurement targets — the global Tranco top-100k — with **the popular websites of 10
individual countries** (the original paper has no country dimension); we upgrade the support test
from "AAAA record presence only" to **AAAA + actual IPv6 HTTPS connectivity testing** (the original
explicitly checks DNS only); and we re-measure in 2026. Core research questions: **do the popular
websites of different countries differ systematically in IPv6 readiness (full / partial /
unavailable)? How is the "landing page supports IPv6 but page resources still depend on IPv4-only
services" phenomenon distributed across countries, and which resource types cause it?**

All measurements are launched from a single vantage point in Japan (no VPN / overseas VPS in phase
one), so that *website country* is the only primary variable.

## 2. The paper we reproduce, and adjacent work

### 2.1 Key facts of the original paper (IMC 2025)

| Item | Original paper |
|---|---|
| Site list | Tranco global top 100k (2024-10-16, ID Z3Z3G) |
| Crawler | OpenWPM + Firefox; loads the landing page, then follows 5 random same-domain links |
| Recorded | All HTTP requests, DNS results, connection IPs, redirects and responses |
| IPv6 test | AAAA record presence only — no actual connectivity test |
| Categories | IPv4-only / IPv6-partial / IPv6-full / loading-failure |
| Headline results | 42.4% of landing pages have AAAA; **only 12.6% fully IPv6-ready**; 29.8% partial; 75% of partial sites depend on ≥3 IPv4-only resources |
| Worst offenders | Advertising ≈ half of high-impact IPv4-only domains; then tracking / CDN / analytics |
| Attrition | 16.8% (12,355 NXDOMAIN + 4,457 loading failures) |
| Vantage | Western U.S. only (residential + academic); authors admit results may vary by location |
| Data | Public at ant.isi.edu/datasets/ipv6 (directly usable for cross-checking our reproduction) |

### 2.2 Closest related work (must be differentiated)

ISOC Pulse 2025 Fellowship study: 28 countries × ~300 sites = 8,500 sites; 67% of initial domains
support IPv6 but only 47% of third-party dependencies do; render-critical resources are worst
(stylesheets 32% / scripts 37% / fonts 35%). **Our differences**: a single fixed vantage point
removes geographic confounds; we test actual connectivity rather than DNS only; 10,000 sites per
country enable rank-stratified analysis; we break down IPv4-only dependencies by resource type and
first/third party; our categories align one-to-one with the original paper's.

## 3. Country selection: the 10 countries and why

Three selection criteria: cover the **full spectrum of user-side IPv6 adoption** (required to answer
whether user-side deployment pulls content-side deployment along); balance **independent vs. global
web ecosystems**; and cover Asia / Europe / North America plus complements. The 10 countries:

| User-side adoption* | Country (role) |
|---:|---|
| 72–78% | India (world leader, Jio-driven; extreme test point) |
| 65–73% | France (Europe's first tier) |
| 63% | Germany (Europe representative) |
| 58% | Japan (vantage point + primary subject) |
| 53% | USA (global cloud/CDN home; market-driven) |
| 49% | UK (classic access/content decoupling: Sky completed network-wide IPv6 in 2016, yet sky.com itself has no AAAA) |
| 45% | China (policy-driven + independent ecosystem) |
| 24% | Korea (developed-economy laggard, Asia) |
| 17% | Italy (developed-economy laggard, Europe) |
| low double digits | Russia (bottom of the spectrum + independent ecosystem) |

*Sources: Google/APNIC/Cloudflare aggregate (2025-12) and APNIC Labs (2025-04); Russia's exact
figure to be verified before the paper is finalized.

**Pre-registered risk rule (fixed before the pilot runs)**: China and Russia are high-risk samples
(GFW / wartime network controls may distort measurements from Japan). If a country's clean-measurement
success rate in the pilot falls below 70%, that country is demoted from a full quota to a case-study
section and its quota is redistributed. The rule precedes the results, forestalling cherry-picking
concerns.

## 4. The dataset: 10 × 10,000 sites

### 4.1 Sources and pipeline

Primary source: the **CrUX (Chrome UX Report) per-country popularity lists, 2026-07 snapshot**
(real Chrome user visits, with a native country dimension; Tranco itself uses CrUX as an input).
Pipeline:

```text
CrUX per-country lists (10 countries) + CrUX global list
        ↓  origin → eTLD+1 aggregation (PSL; plus bank.in / service.gov.uk)
        ↓  filters: pure infrastructure & ad-tech domains, Google per-country search mirrors, invalid TLDs
        ↓  three-level country classification (see 4.2)
        ↓  ordering (in-country bucket → #origins in top bucket → global bucket → name)
        ↓  top 10,000 per country + 1,000-site backup pool per country
```

### 4.2 Three-level country classification (method + evidence recorded per row)

1. **ccTLD** (52.5% of rows): .jp/.cn/.kr/.de/.in/.fr/.it/.uk/.ru → the respective country;
   US-specific TLDs .gov/.mil/.edu → USA; .su/.рф → Russia. Hong Kong / Macau / Taiwan suffixes are
   not mapped to China. Genuine foreign ccTLDs (.tw/.br/.es and 90+ more) are excluded outright to
   prevent cross-country leakage.
2. **CrUX market concentration** (39.9%): a non-ccTLD domain appearing in ≤3 of our 10 country lists
   is assigned to the country where it ranks highest (evidence recorded, e.g. `crux only in: kr(1000)`);
   appearing in ≥4 lists → global site, kept only if covered by the curated dictionary.
3. **Curated dictionary** (~400 entries): target-market cases (baidu.com→China, naver.com→Korea) and
   global companies by headquarters (google.com→USA, samsung.com→Korea, bbc.com→UK).

Marquee sites verified present (yahoo.co.jp, taobao.com, flipkart.com, dailymail.com, gosuslugi.ru,
etc.), and each country's top 15 was manually sanity-checked.

### 4.3 Quality depth: 9 countries pass, China does not

Criterion: how deep into a country's list must we dig to fill 10,000 sites. For 9 countries the
10,000 sites all fall **within the country's top-50k rank bucket**, with candidate pools 13–66×
larger than what we take (JP 664k / US 535k / DE 577k / IN 545k / GB 517k / FR 485k / IT 404k /
RU 380k / KR 138k). **China's candidate pool is only 20,617** — CrUX telemetry must reach Google
servers, which the GFW blocks, so the panel reduces to "mainland users who can reach Google."
The top ~2,000 entries are credible (qq/baidu/taobao/banks/universities); beyond ~3,000 the list
fills with panel artifacts (cross-border e-commerce ERPs, corporate intranets, proxy services,
gray-market sites).

### 4.4 The China hybrid: why neither pure CrUX nor pure Chinaz

This is the **most important design decision** in the dataset. Rationale and evidence:

The **Chinaz (站长之家) ranking** is ordered by "Baidu weight" — an SEO metric that *estimates
search visibility* from Baidu keyword rankings; it is not traffic data. Its failure region is
complementary to CrUX's, with hard evidence on both sides:

| Evidence | Numbers |
|---|---|
| CrUX fails in the tail | China pool 20,617 (1/7–1/30 of other countries); tail contains jmcomic piracy mirrors, ipzan proxy services, and similar panel artifacts |
| Chinaz fails at the head | Pinduoduo at Chinaz **#1461** (CrUX China #32); Xiaohongshu #217 (CrUX #14); Meituan #263; Douyin #68 (CrUX #15) — while SEO content sites rank absurdly high: name-generator yw11.com #56, bendibao.com #25, tianqi.com #32 — none of which appear in CrUX real-user data at all |
| Divergence of the two lists | Only **48 of the Chinaz top 100** appear anywhere in the CrUX China 10k |
| Agreement at the true head | bilibili #7/#6, Zhihu #21/#19, Weibo #10/#23, Ctrip #12/#21 — strong concordance, validating each list's trustworthy zone |

**Final design**: China sample = **CrUX head 3,000 (real-user behavioral signal) + Chinaz fill 7,000
(domestic-view depth)**, with 633 sites on both lists. Every row carries a `list_source` column
(crux / chinaz / both) for a source-sensitivity analysis in the paper (compute all IPv6 metrics
separately per source and show robustness). The 3,000 cut point can itself be sensitivity-checked
(2,000 / 3,000 / 4,000).

Chinaz collection: on 2026-08-27 we fetched the first 600 pages of the ranking = 18,000 records with
zero failed pages; pages 2 and 350 were independently re-fetched and matched row-for-row; after
eTLD+1 deduplication, 12,387 unique domains remain, headed by baidu/qq/sohu/163/eastmoney/sogou/
bilibili/so.com/douban/weibo. The fetch script and raw shard files are preserved.

**Cross-validation highlight (for the paper)**: China's official National IPv6 Deployment Monitoring
Platform (china-ipv6.cn, operated by CAICT) publishes *domestic-vantage* IPv6 support levels for
Chinese websites. Comparing our Japan-vantage results against this official inside view — the
inside/outside divergence is itself a finding.

### 4.5 Final dataset statistics (sites_10x10000_cnfixed)

- 100,000 rows, 10 countries × 10,000, zero duplicate domains; plus a 1,000-site backup pool per
  country (China's backup comes from subsequent Chinaz ranks).
- Classification mix: ccTLD 52,521 | CrUX concentration 39,890 | Chinaz 7,000 | curated 403 | other 186.
- Flags: needs_review 7,104 (multi-country appearances — audit by sampling); government 3,622
  (mostly India ~1,300 and China ~1,200 — a real phenomenon; analyses can run with/without);
  education 567; adult_suspect 355 (keep-or-drop is an ethics-policy decision; backups fill gaps);
  cc_variant_of_global 33 (amazon.co.jp etc., kept under the "serves that market" principle).
- Ordering: `in_country_pos` is a deterministic sequence number, not an exact popularity rank;
  **use `crux_country_bucket` (1000/5000/…/50000) as the rank stratum variable in analyses** —
  it directly supports "does IPv6 readiness decay with rank" stratification.

### 4.6 Schema

| Column | Meaning |
|---|---|
| domain | eTLD+1 (measurement entry point: `https://{domain}/`, follow redirects) |
| country | Japan / China / … / Russia |
| in_country_pos | in-country position 1–10000 (deterministic, not an exact rank) |
| crux_country_bucket | in-country CrUX bucket (1000/5000/10000/50000; empty for Chinaz rows) |
| crux_global_bucket | global CrUX bucket (empty if unlisted) |
| n_origins_top_bucket | #origins of this domain in the country's top-1000 bucket (popularity proxy) |
| classification_method | ccTLD / target_market_crux / manual_curated / chinaz_rank |
| evidence | classification evidence (suffix, per-country buckets, Chinaz rank, …) |
| flags | needs_review / government / education / adult_suspect / cc_variant_of_global / legacy_su |
| list_source | crux / chinaz / both (for the China sensitivity analysis) |

## 5. Statistical power: why this scale suffices

Two-proportion tests (α=0.05, power 80%): n=100/country detects ~20pp country differences;
n=1,000 detects ~6pp; **at n=10,000 the per-country CI is ±1pp** — more than enough for the RQs.
The real value of scale is rank-stratified analysis and the long-tail third-party ecosystem.
With 10 countries there are 45 pairwise comparisons — apply Holm/BH correction, or aggregate into
high/mid/low-adoption groups. Resource-level analyses (RQ4) operate on resource domains, adding
1–2 orders of magnitude of observations.

## 6. Handoff to measurement (for B)

1. **Run `sites_pilot_200.csv` first** (20 sites × 10 countries) to shake out the pipeline:
   Playwright + Chromium loads the landing page → record all requests → extract hostnames →
   A/AAAA resolution → **actual IPv6 HTTPS connectivity test for every AAAA domain** (our key
   improvement over the original) → CSV out.
2. Pilot checkpoints: anomaly rate of the 20 Chinese sites when accessed from Japan (geo-blocking /
   degradation), Russian site reachability, timeouts and bot walls; these trigger (or not) the
   demotion rule in §3.
3. Full-run budget for 100k sites: ~18s average page load, 10–15 parallel contexts → 2–3 days of
   crawling + 0.5 day retries; deduplicated DNS for 300–500k hostnames takes hours; connectivity
   testing half a day. **≈4 days of machine time on one box; allow 1–2 calendar weeks.**
   The machine must have native IPv6 (self-check with `curl -6` first). Store trimmed per-request
   rows (~2–4GB), not HAR files.
4. Expect attrition ≤ the original's 16.8% (Tranco); CrUX-based lists should fare better. Classify
   NXDOMAIN/parked as loading-failure and refill from the backup pool. Replicating the original's
   "landing page + 5 subpages" protocol costs 6×; do it for a 10% subsample at most.
5. The original paper's public data (ant.isi.edu/datasets/ipv6) is available for method alignment
   and result comparison.

## 7. Limitations (material for the paper)

CrUX buckets are magnitude classes, not exact ranks; the China sample is a two-source composite
(mitigated by the `list_source` sensitivity analysis); Chinaz is an SEO-visibility metric (fetched
2026-08-27 — cite with date); country tails contain some adult/junk domains (flagged best-effort);
single-vantage results do not generalize to other vantage points (which motivates phase two);
China's CrUX panel bias and GFW effects on Japan-vantage measurements must be separated explicitly
in the discussion.

## 8. File inventory

| File | Contents |
|---|---|
| `sites_10x10000_cnfixed.csv.gz` | **Main dataset**: 10 countries × 10,000 sites (China hybrid applied) |
| `sites_backup_10000_cnfixed.csv.gz` | Backup pool: 1,000 sites per country |
| `sites_pilot_200.csv` | Pilot: top 20 per country |
| `sites_1000.csv` / `sites_backup.csv` | Light version (100+30 per country) for quick experiments |
| `chinaz_top.csv` | Chinaz top-600-pages capture (12,387 unique domains with original ranks) |
| `build_dataset.py` | Main pipeline (classification / ordering / selection; fully reproducible) |
| `fetch_chinaz_top.py` / `merge_cn.py` | Chinaz fetcher and China-sample merger |
| `methodology.md` / `crux_quality_report.md` | Earlier process documents (this report supersedes them) |

## 9. Key references

- Thottungal Valapu & Heidemann. *Towards a Non-Binary View of IPv6 Adoption.* ACM IMC 2025.
  (arXiv:2507.11678; data: https://ant.isi.edu/datasets/ipv6)
- ISOC Pulse. *The Web Looks IPv6-Ready Until You Look Beneath the Surface.* June 2026.
- Ruth et al. *Toppling Top Lists.* ACM IMC 2022. (basis for top-list choice)
- CrUX per-country lists: https://github.com/InternetHealthReport/crux-top-lists-country ;
  global list: https://github.com/zakird/crux-top-lists
- Chinaz ranking: https://top.chinaz.com/all/ ; National IPv6 Deployment Monitoring Platform:
  https://china-ipv6.cn
- Adoption figures: Google IPv6 Statistics; APNIC Labs; ISOC Pulse (April 2026)
