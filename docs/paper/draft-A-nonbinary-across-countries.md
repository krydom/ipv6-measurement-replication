# Draft A — A Non-Binary View of IPv6 Adoption, Across Countries and Beyond the AAAA Record

> Storyline A from the 2026-09-19 decision list: replicate the non-binary classification, extend it to ten national top lists, add reachability and three dependency scopes. Numbers are taken from `docs/findings.md` (A1–A11, A23, A24, C1–C11) and the reports under `results/`. Items marked **[TODO]** are figures that have not been drawn yet or decisions for the advisor.
>
> Authors: [lsh], [krydom], [advisor] — The University of Tokyo. Target length: IMC/PAM short-to-full paper (8–12 pages).

---

## Abstract

Thottungal Valapu and Heidemann (IMC 2025) argued that IPv6 adoption on the web is not binary: a site whose home page has an AAAA record may still depend on IPv4-only third-party resources, and they classified the Tranco top-100k into *full*, *partial* and *IPv4-only*. We replicate their method, verify that our classifier is site-for-site identical to their published lists (precision = recall = 100% on all three of their snapshots), and re-measure their 2024 list in August 2026, extending their three-point series to four. We then ask what the non-binary view looks like when the target is not one global list but the 10,000 most-visited sites in each of ten countries, and when "has an AAAA record" is replaced by "an IPv6 TLS connection actually succeeds". Across 300k page loads from a single Japanese vantage point, we find: (i) the original numbers hold and adoption is accelerating (full 11.5 → 14.6% on a balanced panel of 77k sites over 22 months, with the last 13 months contributing more than the preceding nine); (ii) national top lists differ by an order of magnitude — full ranges from 19.1% (India) to 3.4% (Japan) and 2.6% (Russia) — and user-side IPv6 penetration explains little of this variation (Spearman ρ = 0.60, n = 10; Japan converts 56% user-side adoption into 15% site-side AAAA); (iii) published AAAA records are almost always reachable (0.7% of AAAA sites unreachable globally), except from Japan into China, where 251 sites concentrate on a handful of China Mobile and China Telecom prefixes; (iv) four fifths of *partial* sites are held back solely by third parties, so the answer to "how much of the web supports IPv6" depends on whose resources one counts: 15.7% (all resources), 19.7% (excluding ads and trackers) or 40.2% (first party only); (v) loading 6,000 sites from an IPv6-only client confirms the labels in one direction and qualifies them in the other: 13% of *full* sites do not load at all because the bare domain the user types has no AAAA record, and 99% of *partial* sites lose at least one resource, 93% a functional one — yet the visible text of 98% of them is unchanged. We release the measurement pipeline, the three-scope classifier and the per-country tables.

## 1 Introduction

Twenty-five years after the first IPv6 deployment guidance, the protocol is used by roughly 45% of Google's users but by a much smaller share of the websites they visit. Most measurements of the content side reduce a website to a single bit: does its domain publish an AAAA record. Thottungal Valapu and Heidemann [TVH25] showed that this bit hides a large intermediate class. Loading a modern page pulls resources from dozens of hostnames, and if any of them is IPv4-only, an IPv6-only client sees a degraded or broken page. Applying this lens to the Tranco top-100k, they found that 42.4% of home pages have AAAA records but only 12.6% of sites are *fully* IPv6-capable; the remaining 29.8% are *partial*.

Their study leaves three questions open, which they name themselves in §4.4 of the paper. First, it never connects over IPv6: an AAAA record is taken as proof of IPv6 service. Second, it measures one global list from one region (the US west coast), so it cannot say whether the pattern differs across countries, even though both CDN selection and advertising ecosystems are regional. Third, it treats every third-party resource identically, so a broken advertising pixel and a missing JavaScript framework count the same.

This paper addresses all three. We first replicate the original study closely enough that the extension is credible: our classifier, run on the authors' published DNS data, reproduces their per-site labels exactly, and our own crawl of their October-2024 list in August 2026 reproduces their headline numbers within the noise they themselves report between adjacent rounds (§4). We then change the target from one global list to ten national lists derived from the Chrome User Experience Report (CrUX) — the 10,000 sites most visited by users in Japan, China, Korea, the United States, Germany, India, France, Italy, the United Kingdom and Russia — chosen to span user-side IPv6 penetration from over 80% to under 10% (§5). For every hostname with an AAAA record we attempt an IPv6 TCP+TLS handshake, giving a *reachability* classification alongside the DNS one (§6). Finally we classify all 229k third-party hostnames observed and report every adoption number under three scopes — all resources, content resources only, first party only (§7).

Our contributions are:

- A verified, open replication of the non-binary classification and a fourth longitudinal point on the original cohort, with a balanced-panel analysis that separates real adoption from list ageing.
- The first cross-national application of the non-binary view. National top lists are far less IPv6-capable than the global list, and the differences between countries are an order of magnitude, uncorrelated with user-side adoption.
- A reachability dimension showing that AAAA records are honest almost everywhere, with one geographically specific exception.
- A three-scope framing that makes explicit how much of "partial" is the site operator's problem and how much belongs to the advertising and CDN ecosystem.

## 2 Background and related work

**The non-binary classification.** [TVH25] load each site's home page and five internal links with OpenWPM, collect every requested hostname, resolve A and AAAA for each, and label the site *full* if every hostname has an AAAA record, *partial* if the landing host has one but at least one dependency does not, *IPv4-only* if the landing host has none, and *loading-failure* if the page does not load. Their dependency categories come from VirusTotal, applied only to the 396 IPv4-only hostnames that appear on 100 or more sites.

**IPv6 adoption measurement.** Prior work measures adoption from the user side (APNIC Labs, Google, Akamai), from DNS scans of top lists (Czyz et al. 2014; Zirngibl et al. 2023 on HTTPS/SVCB records), and from CDN vantage points. Top-list methodology itself is a research topic (Pochat et al. 2019 on Tranco; Ruth et al. 2022 on CrUX as a user-centric alternative). We use both: Tranco for comparability with [TVH25], CrUX for the national lists.

**Third-party dependencies and centralisation.** Kashaf et al. (IMC 2020) quantified how much of the web depends on a few third-party providers; Iordanou et al. (IMC 2018) showed that tracking ecosystems are regional. Our three-scope analysis inherits this framing: the IPv6 status of a page is the conjunction of the IPv6 status of the organisations it embeds.

## 3 Method

### 3.1 Crawler and classifier

We reimplement the [TVH25] protocol in Playwright/Chromium. For each site we load `https://{domain}/` with a 30-second timeout, wait for network idle, then follow five deterministically sampled same-site links (the authors used OpenWPM's random click on the same hostname; the difference is calibrated in §4.1). All requested URLs are recorded; hostnames are deduplicated and resolved for A and AAAA against a fixed public resolver (8.8.8.8), with a per-vantage cache because third-party hostnames repeat across sites. The landing host after redirects, not the apex domain, determines the home-page label, which we confirmed matches the authors' `root_fqdn` for 90.7% of sites and is the cause of a 7-point difference in AAAA rate when done otherwise (C6).

We deviated from the original in two documented ways and measured the effect of each. Our entry URL is `https://` where theirs is `http://`; a follow-up pass with `http://` for every failed site recovers 13% of failures (2,772 sites on the fixed cohort) and brings the loss rate from 20.8% to 18.0%, matching their 18.2%. Their entry is the bare eTLD+1 with no `www.` fallback; a sensitivity pass with fallback shows that 2.4% of the Tranco list is reachable only under `www.`, and that 90% of those sites are recorded as `dnsNotFound` in the authors' own failure data (C11). Applying the correction to their 2025-07 round lowers their loss from 18.2% to 15.9% and moves adoption rates by at most 0.4 points.

### 3.2 Reachability

For every hostname with an AAAA record we open a TCP connection to port 443 over IPv6 and complete a TLS handshake with SNI. A site is *AAAA-but-unreachable* if its landing host has an AAAA record and this probe fails from our vantage point, with the probe repeated on a second day. Sites reachable only over `http://` are excluded from the reachability denominator (`n/a_http`), which matters: without the exclusion the count is inflated by 50%.

### 3.3 Failure ladder and second vantage

Loading failures are not deaths. Every failed site goes through a verdict ladder: authoritative NXDOMAIN (`dead_domain`), registered but no address (`no_address`), address but no TCP/TLS (`server_down`), and reachable by a lightweight HTTP probe but not by the browser (`browser_only`). A collaborator repeated the ladder from a residential network in Japan; agreement with the datacentre vantage was 97.0%, 97.9% and 94.7% on the three campaigns, and 1.6–4.7% of failed sites were reachable only from the residential network — an upper bound on datacentre discrimination, concentrated in Chinese and Indian sites (A7).

### 3.4 Dependency categories and scopes

We query VirusTotal's domain categorisation (academic API) for every observed third-party FQDN, falling back to eTLD+1, a curated infrastructure table, EasyList/EasyPrivacy membership and hostname tokens, in that order. VirusTotal alone labels only 27% of the blocking host–site pairs (cookie-sync and RTB hosts are mostly unlabelled), so the fallback chain is what makes full coverage (229,216 hosts) possible; a `source` column allows the VirusTotal-only view for comparison with [TVH25].

Three scopes are reported for every adoption number. **Scope A** (paper scope) counts all resources and is comparable to [TVH25]. **Scope B** (content scope) drops resources categorised as advertising or tracking before classifying; we report a lower bound (uncategorised blockers count as content) and an upper bound (uncategorised dropped). **Scope C** (operator scope) counts only first-party hostnames.

### 3.5 Targets and vantage

Three campaigns were run from a ConoHa VPS in Osaka (AS58791, native IPv6) between 28 August and 6 September 2026 at 12 concurrent browsers. *Fixed cohort*: the authors' Tranco list Z3Z3G (2024-10-16). *Fresh cohort*: Tranco W36Q9 (2026-08-27), generated with the same configuration; overlap with the fixed cohort is 67.7%. *National lists*: for each of the ten countries, the 10,000 eTLD+1 domains with the most CrUX origins in the country in July 2026, classified as national by ccTLD (52.5%), CrUX market concentration (39.9%), a Chinese supplement from Chinaz (7.0%, because CrUX covers only ~3,000 Chinese sites) and a manual dictionary (0.4%). The national lists have no duplicate domains and a 1,000-site backup pool per country used to refill loading failures. For the national lists we enabled the `www.` fallback, since CrUX origins are mostly `www.` hosts; the share of sites that needed it is itself a finding (§5).

Ethics: the vantage served an explanatory page on port 80 with an opt-out address; no site received more than seven page loads per campaign; no personal data was collected.

## 4 Replication

### 4.1 Classifier equivalence

Running our classifier on the authors' published resolution data for all three of their rounds reproduces their official *full* lists with precision and recall of 100% (C1). The headline numbers 42.4 / 12.6 / 29.8 are those of the 2025-07-23 round with successfully crawled sites as the denominator, and they require the home-page-plus-five-links dependency set; with home page only, *full* is 1.5–2 points higher (C2), which the paper itself reports as 12.5 → 14.1%.

### 4.2 The fourth point

**Table 1. Fixed cohort (Tranco Z3Z3G), successful sites as denominator.**

| Round | Loss | Home AAAA | Full | Partial |
|---|---:|---:|---:|---:|
| [TVH25] 2024-11 | 16.8% | 41.8% | 12.0% | 29.8% |
| [TVH25] 2025-04 | 17.7% | 42.7% | 12.3% | — |
| [TVH25] 2025-07 | 18.2% | 42.4% | 12.6% | 29.8% |
| Ours 2026-08 | 18.0% | 44.0% | 14.6% | 29.4% |
| Ours 2026-08, fresh cohort | 17.1% | 45.6% | 15.7% | 30.0% |

On the balanced panel of 77,455 sites that loaded in all four rounds, *full* goes 11.5 → 11.9 → 12.3 → 14.6% and home-page AAAA 41.9 → 42.7 → 42.9 → 45.0%. The last 13 months added 2.3 points of *full*, more than the preceding nine months combined, and almost all of it is *partial* → *full* (sites finishing the job), not IPv4-only → anything. *Partial* is flat.

### 4.3 Noise floor and repeatability

*Full* is a knife-edge label: it flips when any one of a median of 17 dependencies changes. In the authors' own data, only 81.7% and 84.6% of *full* sites keep the label between adjacent rounds (5 and 3 months apart). Our per-month transition rates across the OpenWPM → Playwright boundary match theirs (full→partial 2.3%/month vs their 2.9–3.8; partial→full 1.4 vs 1.3), and two of our own crawls three days apart agree on 98.8% of sites (96.2% for *full*). Changes of a point or two in *full* between rounds are therefore real drift rather than measurement noise, but sub-point changes are not interpretable (A8, C7, C8).

### 4.4 What loss means

Of the 18.0% of the fixed cohort that never loads, 64% are domains that are registered but publish no address, 19% have an address but no TCP/TLS service, 11% are NXDOMAIN, and only 2.5% respond to a lightweight probe but not to a browser. Two thirds of our failures also failed in all three of the authors' rounds. The fresh cohort has only 235 NXDOMAIN domains (0.2%) but the same ~13% of no-address domains: "DNS popularity" and "has a website" are different things, and this gap is a property of Tranco itself rather than of list ageing (A7, B2). The CrUX lists, built from real browser visits, lose 6.3% after refill.

## 5 Ten countries

**Table 2. National top-10,000 lists, Japanese vantage, September 2026. Denominator = successfully loaded sites (98.8k).**

| Country | Loss | Home AAAA | Full (A) | Partial | Full (C) | AAAA but unreachable | Needed `www.` |
|---|---:|---:|---:|---:|---:|---:|---:|
| UK | 2.9% | 44.8% | 9.1% | 35.7% | 40.8% | 15 | ≤2.8% |
| India | 9.3% | 40.5% | 19.1% | 21.4% | 37.9% | 25 | ≤2.8% |
| Germany | 1.7% | 40.2% | 11.3% | 28.9% | 34.5% | 43 | ≤2.8% |
| France | 3.0% | 38.3% | 11.0% | 27.3% | 34.3% | 11 | ≤2.8% |
| USA | 6.0% | 38.2% | 10.5% | 27.6% | 32.2% | 7 | ≤2.8% |
| Italy | 4.8% | 33.5% | 9.3% | 24.2% | 30.7% | 21 | ≤2.8% |
| China | 12.3% | 31.5% | 15.5% | 16.0% | 28.3% | 251 | 19.9% |
| Korea | 8.3% | 19.3% | 9.5% | 9.8% | 18.4% | 7 | 2.7% |
| Japan | 9.1% | 15.0% | 3.4% | 11.6% | 12.2% | 8 | 17.7% |
| Russia | 4.4% | 6.8% | 2.6% | 4.3% | 6.3% | 67 | ≤2.8% |
| All | 6.3% | 30.8% | 10.1% | 20.7% | 27.6% | 454 | — |

Three observations.

**National lists are less IPv6-capable than the global list.** The pooled ten-country *full* rate is 10.1% against 15.7% for Tranco. The global top-100k is dominated by large US-hosted properties; the sites a country's users actually visit are smaller, more locally hosted, and less often behind a global CDN.

**The spread between countries is an order of magnitude.** Home-page AAAA runs from 44.8% (UK) to 6.8% (Russia); *full* from 19.1% (India) to 2.6% (Russia) and 3.4% (Japan). The ranking is stable across scopes (C-full: UK 40.8 … Japan 12.2, Russia 6.3), across the CrUX country-rank tiers (Germany's top-1,000 reaches 50.7% AAAA; Russia never exceeds 8% in any tier; Korea has the strongest head effect, 33.0% in the top-1,000 falling to 17.6% in the tail), and across the two Chinese list sources (CrUX-derived sites 39.2% AAAA, Chinaz-derived 28.4%; *full* 16.8 vs 14.9%).

**User-side adoption does not predict site-side adoption.** Against the median of APNIC, Google and Cloudflare Radar user-side estimates, Spearman ρ between user-side and site-side AAAA is 0.60 (n = 10; 0.36 after dropping the two countries whose user-side figures are unreliable). Japan converts 56% user-side adoption into 15% site-side AAAA (supply/demand ratio 0.27, the lowest); France has the largest absolute gap (84.5% users, 38.3% sites); Italy and Korea have *more* site-side than user-side adoption (ratios 1.87 and 1.10) because their top sites are fronted by global CDNs that provide IPv6 regardless of the domestic access network (A24). "Content follows users" does not hold in cross-section. **[TODO: figures/supply_demand_*.pdf as Fig. 1]**

**Entry-point conventions differ by region.** 17.7% of Japanese and 19.9% of Chinese sites load only under `www.`; the bare domain has no address. Measurements that enter at the eTLD+1 — including [TVH25] — systematically undercount East Asian reachability (C11).

**Public-sector sites reflect mandates.** Government sites are 67.5% AAAA / 41.9% *full* in China and 56.1% / 22.8% in the US, against 27.1% / 12.3% for Chinese non-government sites; they are 0.5% AAAA in Korea, 10.4% in India and 11.1% in France. Government sites are also the ones most sensitive to vantage: Indian government portals fail 33.6% of the time from Japan against 7.5% for non-government sites (A2, A15).

## 6 Reachability: are AAAA records honest?

Globally, yes. On the fixed cohort, 258 sites (0.7% of sites with a home-page AAAA) publish a record that does not accept an IPv6 TLS connection from Japan; *full* drops from 14.6% (DNS scope) to 14.2% (reachability scope). At the dependency level the rate is ≤0.2%.

The exception is China, seen from Japan: 251 unreachable sites, against 7–67 in every other country. They are not random. On China Mobile's 2409:8c6a::/32, 33 of 52 sites are unreachable; several China Telecom 240e::/ blocks are 50–85% unreachable; CERNET and CERNET2 are 11–13%. Outside China the only comparable cluster is Timeweb in Russia (25 of 69). Whether this is routing, filtering or unprovisioned service cannot be decided from one vantage; we planned an in-country round but it was cancelled. We report the prefix table so that others with Chinese vantage points can (A1, A17).

## 7 Three scopes: whose IPv6 is it?

**Table 3. Full rate under three scopes.**

| Cohort | A: all resources | B: content only (lower–upper) | C: first party | Partial held back only by third parties |
|---|---:|---:|---:|---:|
| Fixed cohort | 14.6% | 18.5–21.2% | 38.5% | 81.2% |
| Fresh cohort | 15.7% | 19.7–22.7% | 40.2% | 81.9% |
| Ten countries | 10.1% | 12.8–15.2% | 27.6% | 84.4% |

Across all three campaigns, four fifths of *partial* sites have already put every first-party hostname on IPv6; the label is earned entirely by embedded third parties. The B/A ratio is 1.26 everywhere, C/A is 2.6–2.7.

Two results explain why B is so much closer to A than to C. First, by number of sites affected, 78% of blocking is by advertising and tracking hosts — but only 13% of *partial* sites are blocked *only* by ads (22–25% upper bound). The typical *partial* site has three or four blockers of mixed kinds: an ad exchange, a CDN asset, a security challenge. Second, dependency categories differ in readiness by a factor of two: advertising and tracking hosts have AAAA 40–44% of the time, security hosts 57%, CDN and hosting 79–80%, fonts and media 85–89%, analytics 87–93% (A9, A11).

**The largest single blocker is one hostname.** `hagen.challenges.cloudflare.com`, the host that serves Cloudflare's bot-challenge script, has only an A record while every other Cloudflare host in our data is dual-stack. It appears in the blocking set of 5,669 fresh-cohort sites; giving it an AAAA record would move *full* from 15.7% to 22.0% with no action by any site operator. The next hostname (`ad.doubleclick.net`) adds 296 sites (A14). We have prepared a note to Cloudflare. **[TODO: decide with advisor whether to disclose before submission]**

**Severity of partial.** Using resource type and category, 69–71% of *partial* sites have a *functional* blocker (script, XHR, stylesheet or document from a non-advertising host), 20% are blocked only by decorative resources (ads, pixels, fonts), and 9% are undetermined. Functional *partial* is 21% of all successful Tranco sites. The IPv6-only client experiment (§8) shows that these blockers do fail, and that the page's text survives anyway (A10, A23).

**Country-specific blockers.** The top blockers in Europe, the US and India are the same three hosts (DoubleClick, the Cloudflare challenge, Microsoft Clarity). China's top blocker is Baidu Analytics (`hm.baidu.com`, embedded on 26.9% of Chinese sites, no AAAA); Russia's are `top-fwz1.mail.ru` and `counter.yadro.ru`; Japan's second is Yahoo! JAPAN's `s.yimg.jp`. A country's *partial* has a nationality (A16).

## 8 IPv6-only clients

The DNS-based labels predict what an IPv6-only client *cannot* fetch; they do not say whether the page is usable. We loaded a stratified sample of 6,000 sites (500 AAAA sites and 100 IPv4-only controls per country) twice from the same VPS five hours apart: dual-stack, then with all IPv4 traffic for the browser's process group rejected by netfilter (name resolution stayed dual-stack; §4 of Draft C measures the DNS layer separately). We recorded every resource's load error and the length of the page's visible text (A23).

**The block works.** 3.6% of IPv4-only controls loaded, all explained by DNS changes between rounds or a `www.` fallback landing on an AAAA host.

**Table 4. IPv6-only outcome by dual-stack label (5,850 sites that loaded dual-stack).**

| Dual-stack label | Sites | Main document loads | Of those: ≥1 resource fails | ≥1 functional resource fails | Visible text < 50% of dual-stack |
|---|---:|---:|---:|---:|---:|
| Full | 1,459 | 87.0% | 8.5% | 6.1% | 0.3% |
| Partial | 3,361 | 76.7% | 98.6% | 93.4% | 2.2% |
| — functional | | | 99.5% | 99.5% | 2.5% |
| — decorative | | | 95.4% | 68.6% | 0.4% |
| IPv4-only (control) | 1,030 | 3.6% | | | |

**13% of "IPv6-full" sites do not load at all.** Almost every main-document failure is `ADDRESS_UNREACHABLE` on the bare domain: sites whose apex has an AAAA record load 98.0% of the time, sites whose apex lacks one 19.7%. This is the apex trap of §9 measured directly, and it is worst in the US, where only 64.8% of AAAA sites load, against 90.0% in Korea.

**Partial is real but mostly invisible.** 98.6% of *partial* sites that load lose at least one resource, and 93.4% lose a script, stylesheet, XHR or document. The DNS prediction is accurate in the direction that matters: 89.9% of hosts that actually fail were predicted blockers (reverse coverage is 39.7%, because once a blocker fails its downstream hosts are never requested). Yet the median ratio of visible text to the dual-stack load is 1.00, and only 2.2% of *partial* sites lose more than half of it. The failing hosts are the ranking of §7 in a different order — DoubleClick 548 sites, the Cloudflare challenge 489, Microsoft Clarity 310, Google Ads 192, TikTok analytics 144, Klaviyo, Trustpilot, Shopify's `monorail-edge`, Yahoo! JAPAN's `s.yimg.jp` — and they are advertising, tracking and bot-challenge layers whose absence leaves the article on the page. The *functional* label is therefore correct about resources (99.5% of functional *partial* sites lose a functional resource; even 68.6% of *decorative* ones do, because some tracking scripts are categorised as social or other) but too strict about usability. A finer measure of breakage — interactivity, JavaScript errors, form submission — is needed to separate "an ad is missing" from "the checkout is missing"; visible text does not.

## 9 Discussion

**The non-binary view survives replication and generalises — and needs a fourth class.** [TVH25]'s numbers are reproducible to the digit, their trend continues, and their three-class structure appears in every national list — but with the classes in very different proportions. The IPv6-only experiment adds a caveat on each side of *full*: one in eight *full* sites is unreachable from the address bar, and most *partial* sites render their content. A user-facing classification should split *full* by apex reachability and *partial* by whether the failing resources are content or instrumentation. A paper that measured only the global list would place site-side IPv6 adoption at 45% or 16% depending on the definition; the ten-country view places it between 7% and 45% by country and between 2.6% and 19% for *full*.

**Which number to report.** We argue for reporting all three scopes. Scope A answers the user's question (will my IPv6-only browser render this page completely); Scope C answers the regulator's or operator's question (has this organisation deployed IPv6); Scope B approximates the user experience if ad blocking is assumed. The difference between A and C is an estimate of the IPv6 debt of the advertising and CDN ecosystem, which is not under any site operator's control, and which one company could reduce by a third of the gap with a single DNS record.

**Limitations.** The IPv6-only experiment rejected IPv4 at the process level on a dual-stack host, so name resolution was still dual-stack and the DNS-chain failures of Draft C are additional to what §8 reports; visible-text length is a coarse usability proxy. One vantage point: Chinese reachability and Indian government losses are visibly vantage-dependent and we could not run the planned in-country rounds; our residential second vantage bounds datacentre discrimination at 1.6–4.7% of failures. Soft failures: 39% of Chinese and 20% of US/UK "successful" loads return a non-2xx main document (bot protection against cloud IPs); such pages have smaller dependency sets and bias *full* upward, and we report a 2xx-only sensitivity in the appendix (A18). Dependency labels: VirusTotal and EasyList disagree on social and analytics hosts; treating social as tracking lowers the functional share by 5–8 points. Correlations on n = 10 countries are descriptive.

## 10 Conclusion

The non-binary view of IPv6 adoption is correct and portable. It is also, we find, mostly a view of the third-party web: the site operator's own deployment is more than twice as advanced as the page a user actually receives, national ecosystems differ by an order of magnitude, and the single largest remaining obstacle to full IPv6 pages is one missing AAAA record at one CDN. Artifacts: pipeline, classifier, per-country tables, blocking-host ranking and the three-scope labels for 280k sites.

---

### Figure list (to draw)

All drawn by `code/analysis/paper_figures.py` → `figures/paper_*.{pdf,png}` (2026-09-22).

1. Supply–demand dumbbell — `figures/supply_demand_*` (from `supply_demand.py`).
2. Four-point trajectory, balanced panel, stacked full/partial/v4only — `figures/paper_trajectory`.
3. Ten countries: AAAA composition and *full* under scopes A/B/C — `figures/paper_country_scopes`.
4. Counterfactual: cumulative *full* vs hosts fixed, and by organisation — `figures/paper_counterfactual`.
5. AAAA rate by dependency category — `figures/paper_aaaa_by_class`.
6. Unreachable prefix table for China (appendix, table not figure).
7. IPv6-only outcome by dual-stack label, by country, and resource failures among *partial* — `figures/paper_ipv6only`.
