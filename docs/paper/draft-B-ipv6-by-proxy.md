# Draft B — IPv6 by Proxy: Who Actually Decides Whether a Country's Websites Speak IPv6

> Storyline B from the 2026-09-19 decision list: the IPv6 decision has moved from webmasters to platforms and CDNs. Built on findings A12, A13, A14, A15, A21, A24, A25 (candidates #1, #2, #3, #6, #7, #13, #15). The replication and ten-country measurement are described briefly as the data source; Draft A has the full method. **[TODO]** marks missing figures or pending checks.
>
> Authors: [lsh], [krydom], [advisor] — The University of Tokyo. Target: IMC/PAM full paper, or a focused CoNEXT/TMA paper if cut to §4–§6.

---

## Abstract

Site-side IPv6 adoption is usually reported as the share of a top list whose home pages have AAAA records, and interpreted as a measure of how many website operators have deployed IPv6. Using 300k browser loads of the Tranco top-100k and the 10,000 most-visited sites in each of ten countries, resolved to origin ASes with a RouteViews RIB, we show that this interpretation is wrong for most of the world. A single company, Cloudflare, originates 65% of all IPv6-enabled home pages across the ten national lists and 70% on the global list; in Korea it is 88%. Sites hosted on a country's own networks have an AAAA rate of 11% against 47% for sites on foreign networks, and in Korea the domestic rate is exactly 0.0% across 5,900 sites. Ten site-building platforms decide IPv6 for another tenth of the web: Cafe24 hosts 10.8% of Korea's top sites at 1% AAAA, and platform-built sites reach *full* IPv6 0.8% of the time against 11.3% otherwise. Because the classification's *full* label requires every embedded third party to be IPv6-capable, it decays exponentially with page complexity — 0.3% of sites with more than twenty dependencies — and its single largest obstacle is one A-only hostname at Cloudflare that, if fixed, would raise the global *full* rate from 15.7% to 22.0%. Where the decision does rest with operators, the strongest predictor is a government mandate: 67% of Chinese and 56% of US government sites have AAAA against 0.5% of Korean ones. We conclude that national IPv6 adoption figures measure, to first order, the market share of a few US infrastructure companies, and propose reporting *native* adoption — sites on domestic networks — alongside the headline number.

## 1 Introduction

Why does Japan, where 56% of users have IPv6, have top websites that support it 15% of the time — while Italy, with 18% user-side adoption, is at 34%? The usual explanations for slow content-side adoption are operator inertia, lack of incentive, and legacy back ends. These explanations assume that website operators are the ones deciding. We show that, for the majority of IPv6-enabled websites in every country we studied, they are not.

The modern web is layered on intermediaries. A site's home page is served by a hosting provider or a cloud; increasingly it is fronted by a reverse-proxy CDN; it is often built and operated by a SaaS platform; and it embeds resources from dozens of third parties. Each layer has its own IPv6 default, and the operator's own choice is only one input. When Cloudflare fronts a site, IPv6 is on unless the operator turns it off. When AWS hosts it, IPv6 is off unless the operator turns it on. When Cafe24 builds it, the operator has no switch.

We make this structure measurable. Starting from the non-binary classification of Thottungal Valapu and Heidemann [TVH25] — *full* if every hostname a page loads has AAAA, *partial* if only the landing host does — we apply it to national top lists and then attribute each site's IPv6 status to the organisation that produced it: the origin AS of its landing address, the CDN in front, the platform that built it, and the third parties it embeds. The result is a decomposition of every country's adoption number into a *native* part and an *imported* part, and an ordering of the organisations whose decisions would move the number most.

Contributions:

- **IPv6 by proxy (§4).** Cloudflare originates 65% of AAAA home pages across ten national lists and 70–71% of the global top-100k; sites on domestic ASes have AAAA 11% of the time vs 47% on foreign ASes. A country's headline number is mostly the Cloudflare share of its top list.
- **Opt-out as a signal (§4.3).** Because Cloudflare defaults to IPv6, a Cloudflare-fronted site without AAAA is an operator who switched it off — the only directly measurable act of resistance. Japan leads at 20.2%.
- **Platformisation (§5).** Site builders decide IPv6 for at least a tenth of the web; platform sites are almost never *full*.
- **Complexity and counterfactuals (§6).** *Full* is structurally a small-site label; the greedy fix ranking is extremely head-heavy, and four US companies separate a 16% web from a 23% web.
- **Mandates (§7).** Where operators do decide, government mandates are visible as 60-point differences.
- **Supply and demand (§8).** User-side adoption explains little of the cross-national variation once the proxy structure is known.

## 2 Data

We reuse the measurement of Draft A, summarised here. Three campaigns from a ConoHa VPS in Osaka (AS58791, native IPv6), 28 Aug – 6 Sep 2026, Playwright/Chromium, home page plus five internal links, all requested hostnames resolved for A/AAAA and probed over IPv6 TCP+TLS. *Tranco fixed cohort* (the authors' 2024-10 list), *Tranco fresh cohort* (2026-08), and *ten national lists* of 10,000 sites each from CrUX 2026-07 (Chinaz supplement for China). Our classifier reproduces the authors' published labels exactly (P = R = 100%); on their list our 2026 numbers are AAAA 44.0% / full 14.6% / partial 29.4% against their 2025-07 figures of 42.4 / 12.6 / 29.8.

**Attribution data.** Origin AS: RouteViews `route-views2` and `route-views6` RIBs of 2026-09-04 (midpoint of the national campaign) loaded into pyasn; longest-prefix match on the first A and first AAAA of each landing host; AS names and registration country from the RouteViews `autnums` list. "Domestic" means the AS registration country equals the site's list country; Cloudflare (AS13335 and AS209242) is broken out separately even for US sites. Cloudflare fronting is also detected from Cloudflare's published address ranges, which agrees with the ASN method. Platforms: signatures on resource URLs and hostnames for Shopify, Wix, Webflow, Squarespace, HubSpot, WordPress.com, Cafe24, Bitrix, Tilda and others (10.7% of national-list sites matched; a lower bound). Organisation of third-party hosts: VirusTotal academic API for all 229k hostnames with EasyList and a curated table as fallback, plus an eTLD+1 → company mapping for the counterfactual. Public sector: structured second-level domains (gov.cn, go.kr, gov.in, gov.uk, nhs.uk, go.jp) and the dataset's government flag for the US.

Caveats: origin AS is not always the contracting hoster (resellers); AS registration country is not owner nationality (Akamai registers in NL, NAVER Cloud's Singapore entity hosts 438 Korean sites) — these are counted as foreign, and for Korea it makes no difference because their AAAA rate is also zero.

## 3 Ten countries, one number each

**Table 1. National lists, Japanese vantage. Denominator = 98,767 successfully loaded sites.**

| Country | Home AAAA | Full | Partial | User-side IPv6 (median of 3 sources) |
|---|---:|---:|---:|---:|
| UK | 44.8% | 9.1% | 35.7% | 52.4% |
| India | 40.5% | 19.1% | 21.4% | 71.0% |
| Germany | 40.2% | 11.3% | 28.9% | 71.8% |
| France | 38.3% | 11.0% | 27.3% | 84.5% |
| USA | 38.2% | 10.5% | 27.6% | 55.5% |
| Italy | 33.5% | 9.3% | 24.2% | 17.9% |
| China | 31.5% | 15.5% | 16.0% | 35.4% |
| Korea | 19.3% | 9.5% | 9.8% | 17.5% |
| Japan | 15.0% | 3.4% | 11.6% | 56.4% |
| Russia | 6.8% | 2.6% | 4.3% | 7.4% |

Read as a measure of operator behaviour, this table says that British operators are seven times more diligent than Russian ones and that Japanese operators are unusually negligent given their users. The rest of the paper shows that most of the variation is elsewhere.

## 4 IPv6 by proxy

### 4.1 Who originates each country's AAAA home pages

**Table 2. Sites with a home-page AAAA record, by origin AS of the IPv6 address.**

| Country | AAAA sites | Domestic AS | Cloudflare | Other global CDN/cloud | Other foreign | HHI of origin AS |
|---|---:|---:|---:|---:|---:|---:|
| Korea | 1,913 | 0.0% | 88.1% | 8.7% | 3.2% | 7,783 |
| UK | 4,482 | 1.1% | 79.3% | 17.1% | 2.6% | 6,239 |
| USA | 3,810 | 20.3% | 72.4% | 6.7% | 0.5% | 5,001 |
| France | 3,826 | 11.7% | 71.3% | 11.5% | 5.5% | 5,132 |
| Italy | 3,351 | 10.4% | 70.3% | 12.9% | 6.4% | 5,033 |
| India | 4,029 | 0.9% | 65.9% | 22.3% | 10.9% | 4,653 |
| Germany | 4,019 | 26.3% | 54.1% | 14.9% | 4.8% | 3,094 |
| Japan | 1,489 | 6.5% | 53.6% | 38.5% | 1.3% | 3,561 |
| Russia | 682 | 44.1% | 45.9% | 1.2% | 8.8% | 2,314 |
| China | 3,036 | 56.0% | 31.3% | 5.3% | 7.4% | 1,241 |
| All | 30,637 | 15.7% | 65.2% | 14.0% | 5.1% | 4,254 |

One company originates two thirds of the IPv6-enabled home pages that users in these ten countries visit. In Korea and the UK the origin-AS market for IPv6 pages is a near-monopoly (HHI 7,783 and 6,239). Only China, where policy has pushed the domestic carriers and the academic network to deploy, and Russia, where Cloudflare fronts only 3.5% of sites, have a domestic majority. On the global Tranco lists the picture is the same and moving: Cloudflare originates 69.7% of AAAA home pages in the 2024 list and 71.2% in the 2026 list, and 85% of all AAAA home pages in the global top-100k are originated by US-registered ASes. Japanese-registered ASes originate 0.3% of the AAAA home pages on the ten-country lists while hosting 4.4% of the sites (A25). **[TODO: figures/asn_providers_*.pdf as Fig. 1]**

### 4.2 Native adoption: the same country, two web hostings

The clearest test is within a country. **Table 3** splits each list by whether the landing host's IPv4 address is on a domestic or a foreign AS.

| Country | AAAA rate, domestic AS | AAAA rate, foreign AS | Share of IPv4-only sites on domestic AS |
|---|---:|---:|---:|
| Korea | 0.0% | 40.4% | 64.9% |
| Japan | 2.3% | 24.5% | 49.0% |
| India | 2.3% | 47.8% | 26.5% |
| Russia | 3.8% | 20.6% | 84.5% |
| UK | 6.5% | 48.9% | 16.4% |
| France | 10.9% | 57.6% | 59.7% |
| Italy | 11.5% | 43.1% | 40.4% |
| USA | 15.8% | 64.3% | 73.4% |
| Germany | 22.4% | 56.1% | 61.3% |
| China | 27.5% | 46.2% | 73.3% |
| All | 11.2% | 46.6% | 56.7% |

Korea's domestic hosting industry has deployed IPv6 for 0 of 5,900 top sites: KT (2,163 sites), SK Broadband (747), NAVER (438) all at 0.0%, LG U+ at 0.2%. Japan's is at 2.3%: Xserver, the largest domestic shared host, 0 of 693; Sakura 2–4%; IIJ 4.4%. India's government hoster NIC is at 1.8%. Russia's Beget 0%, DDoS-Guard 0.1%. European domestic hosters are better (Hetzner 30%, IONOS 43%, Aruba 28%, OVH 14%). China's domestic figure hides a split between carriers (ChinaNet 52%, Unicom 44%, CERNET 71%) and clouds (Alibaba 7.5%, Tencent 6.8%): the mandate reached the carriers and not the clouds.

The other large foreign hoster is Amazon, and it pulls the other way. AS16509 hosts 32.9% of Japan's top sites at 12% AAAA, 22% of India's at 28%, 16% of Korea's at 6.5%; AWS does not enable AAAA on CloudFront or ALB by default. Cloudflare fronts 35–37% of the global list at 86–87% AAAA. **The headline number of a country is, to first order, its Cloudflare share minus its AWS share.**

### 4.3 Opt-out: measuring resistance

Cloudflare enables IPv6 by default, and the only way for a fronted site to lack an AAAA record is for the operator to disable "IPv6 Compatibility" in the dashboard. This is the one place where the operator's active choice against IPv6 is observable. **Table 4** gives the share of Cloudflare-fronted sites with no AAAA.

| Japan | USA | Korea | UK | Germany | France | Italy | China | India | Russia |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20.2% | 18.1% | 12.1% | 11.6% | 11.5% | 11.1% | 10.0% | 9.4% | 7.4% | 5.9% |

Japan, with the highest user-side adoption in the group after France, has the highest opt-out rate. Common reasons in operator forums are back ends that log, rate-limit or geolocate by IPv4 address and break when the proxy forwards an IPv6 client. Cloudflare's second ASN, AS209242, shows AAAA rates of only 31–46% versus 72–88% on AS13335 across all campaigns, which we suspect corresponds to a product tier with different defaults. **[TODO: confirm with Cloudflare or documentation before claiming]**

## 5 Platformisation

Site builders and commerce platforms serve pages from their own infrastructure and embed their own telemetry; the operator neither chooses the hosting AS nor can change the platform's dependencies. Matching resource fingerprints on the national lists (a lower bound of 10.7% of sites):

| Platform | AAAA rate | Note |
|---|---:|---|
| Webflow | 72.6% | |
| Shopify | 50.3% | *partial* 49.5%: `monorail-edge.shopifysvc.com` has no AAAA |
| HubSpot | 45.9% | |
| WordPress.com | 34.2% | |
| Wix | 6.4% | |
| Squarespace | 5.7% | |
| Bitrix | 4.3% | Russia |
| Tilda | 2.4% | Russia |
| Cafe24 | 1.0% | hosts 10.8% of Korea's top-10k |

Cafe24 alone accounts for a tenth of Korea's list; Bitrix and Tilda for 11.4% of Russia's. Across platforms, sites reach *full* 0.8% of the time against 11.3% for non-platform sites: even where the platform enables AAAA, its own infrastructure hosts hold the site at *partial*, and the operator cannot fix either (A21).

## 6 Complexity and counterfactuals

### 6.1 *Full* is a small-site label

The *full* label requires the conjunction of every dependency's IPv6 status. **Table 5** gives *full* rate by number of distinct hostnames a site loads (ten-country lists; Tranco is the same shape).

| Hostnames | 1 | 2–5 | 6–10 | 11–20 | 21–50 | 51+ |
|---|---:|---:|---:|---:|---:|---:|
| Full rate | 24.6% | 19.1% | 10.5% | 4.3% | 0.3% | 0.0% |
| Home AAAA rate | 25–42% across bins | | | | | |

Home-page AAAA is flat across bins; *full* decays roughly as p_home · p_3p^n. The median *full* site loads 2 hostnames; the median *partial* site 17. A share of cross-national differences in *full* is therefore a difference in page complexity: Japanese *partial* sites load a median of 27 hostnames, Chinese 7. The five-internal-links protocol amplifies this — 23.5% of Japanese sites whose home page is *full* become *partial* through their internal pages, against 6% for Korea (A13).

### 6.2 Who is holding the web at *partial*

For each *partial* site we take its blocking set (hostnames without AAAA, including first-party subdomains) and greedily "fix" the hostname, then the organisation, that promotes the most sites to *full*.

| Step | Tranco fresh cohort | Ten countries |
|---|---:|---:|
| Baseline *full* | 15.7% | 10.1% |
| + `hagen.challenges.cloudflare.com` | 22.0% (+5,243 sites) | 13.4% |
| + all Cloudflare hosts | 22.0% | 13.4% |
| + Google | 22.5% | — |
| + Microsoft | 22.9% | — |
| + Amazon | 23.2% | 14.3% |
| + 15 organisations | 24.4% | — |
| + 100 hostnames | 25.0% | — |

The distribution is extremely head-heavy because 30–35% of *partial* sites have a single blocker and the most common single blocker is the same everywhere: the hostname serving Cloudflare's bot-challenge script has only an A record, while `challenges.cloudflare.com` itself and every other Cloudflare host are dual-stack. It is a `fetch` resource — functional, not decorative. Per country the first fix moves the UK from 9.1% to 17.4%, France 11.0 → 15.9, Germany 11.3 → 15.4, the US 10.5 → 14.9. Beyond the head, 40% of *partial* sites have six or more blockers and no small fix reaches them. The ranking is not a DNS artefact: when 6,000 of these sites are loaded from a client with IPv4 rejected, 89.9% of the hosts that actually fail are predicted blockers, and the most frequent real failures are DoubleClick (548 sites), the Cloudflare challenge host (489), Microsoft Clarity (310), Google Ads, TikTok analytics, Klaviyo, Trustpilot, Shopify's `monorail-edge` and Yahoo! JAPAN's `s.yimg.jp` — the same organisations in the same order (A23). National ecosystems appear at rank two: Baidu Analytics in China (on 26.9% of Chinese sites, no AAAA), `counter.yadro.ru` and `top-fwz1.mail.ru` in Russia, `s.yimg.jp` in Japan (A14, A16). On the dependency side, Amazon-hosted third parties are a blocker for 70% of Japanese and 67% of US *partial* sites; the blockers of Chinese *partial* sites are led by China Mobile (32%), Russian ones by VK (35% + 21%) (A25).

## 7 Where operators do decide: mandates

Structured second-level domains classify organisation type at zero cost. Government sites are at 67.4% AAAA / 41.8% *full* under gov.cn (2017 action plan and 2021 deployment notice) and 51.8% under edu.cn; 56.1% for US government sites (OMB M-21-07); go.jp is 31.2%, Japan's highest category against 14.9% for co.jp. Where there is no site-side mandate, the public sector is the laggard: go.kr 0.5%, ac.kr 0.6%, gov.in 10.4% (hosted by NIC), nhs.uk 14.4% against 48.4% for co.uk. Korea's 19.3% is almost entirely its .com-style flat domains — that is, its Cloudflare-fronted sites (A15).

This is the one layer where the decision demonstrably sits with the operator's organisation, and it is where policy shows up as a 60-point difference between countries.

## 8 Supply does not follow demand

Against user-side adoption (median of APNIC, Google and Cloudflare Radar), site-side AAAA has Spearman ρ = 0.60 (n = 10; 0.36 without the two countries with unreliable user-side data). Japan's supply/demand ratio is 0.27; Italy's is 1.87 and Korea's 1.10 because their top sites are fronted by Cloudflare, which does not care about the domestic access network. France has the largest absolute gap (84.5% users, 38.3% sites). The two "aligned" countries are the UK (gap 8 points, via CDN) and China (4 points, via mandate on both sides) (A24). Once the proxy structure of §4 is known, the weak correlation is expected: the content side is provided by a handful of global companies whose defaults are set once for all countries. **[TODO: figures/supply_demand_*.pdf]**

## 9 Discussion

**What adoption figures measure.** For eight of ten countries, "share of top sites with AAAA" is dominated by the share of top sites fronted by one US company, minus the share hosted on another US company's default-off cloud. The number is real — users on those sites do get IPv6 — but it is not a measure of the domestic hosting industry, and treating it as one misdirects policy. We propose reporting *native adoption* (AAAA rate of sites on domestic ASes) alongside the headline: Korea 0.0%, Japan 2.3%, India 2.3%, Russia 3.8% … China 27.5%.

**Fragility.** A country whose IPv6 web presence is 88% one company's is exposed to that company's product decisions. The AS209242 tier and the challenge hostname are two examples already visible in the data.

**Actionable ranking.** The counterfactual ranking is an ordered to-do list for the organisations that can move the number: Cloudflare (one AAAA record, +6 points globally), AWS (a dual-stack default, most of the IPv4-only sites in the UK and India), Cafe24 and the Korean carriers, Xserver and Sakura in Japan, Baidu and China's clouds, VK/Mail.ru. Operators appear only in the mandate layer.

**Relation to prior work.** Centralisation of hosting and third-party dependencies (Moura et al. IMC 2020; Kashaf et al. IMC 2020; Zembruzki et al. NOMS 2022) has been measured for availability and privacy; we show it is also the main determinant of a protocol transition that is usually attributed to end operators.

**Limitations.** The counterfactual counts sites that would become *full* by the DNS definition; the IPv6-only experiment shows that most *partial* pages already render their text without the blocked hosts, so the user-visible gain of a fix is smaller than the label change, and 13% of *full* sites remain unreachable at the apex regardless (Draft C). Single vantage in Japan (CDN mapping is location-dependent for a minority of hosts; the origin-AS analysis uses the first address returned to our resolver). Platform detection is a lower bound. Opt-out inference assumes Cloudflare's default was on when the site enrolled. Domestic/foreign uses AS registration country. n = 10 countries.

## 10 Conclusion

The non-binary classification of [TVH25] asks whether every organisation a page depends on speaks IPv6. Asking who those organisations are turns a table of national adoption rates into a short list of companies. In most of the world IPv6 on the web is imported; the exceptions are the countries that mandated it and the few hosters that deployed it on their own.

---

### Figure list

All drawn by `code/analysis/paper_figures.py` (→ `figures/paper_*`) or the analysis scripts named (2026-09-22).

1. Per-country composition of AAAA home pages by provider type — `figures/asn_providers_*` panel (a) (`asn_report.py`).
2. Domestic vs foreign AS AAAA rate per country — `figures/asn_providers_*` panel (b).
3. Opt-out rate per country — `figures/paper_optout`.
4. *Full* and home-AAAA rate vs dependency count, Tranco and ten-country — `figures/paper_deps_vs_class`.
5. Counterfactual: cumulative *full* vs hosts fixed (a) and vs organisations fixed (b) — `figures/paper_counterfactual`.
6. Supply–demand dumbbell — `figures/supply_demand_*` (`supply_demand.py`).
