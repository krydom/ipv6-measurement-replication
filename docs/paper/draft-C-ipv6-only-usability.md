# Draft C — Can an IPv6-Only Client Use the Web? Three Layers of Readiness Behind the AAAA Record

> Storyline C from the 2026-09-19 decision list: IPv6-only usability. Built on findings A1, A10, A17, A20, A22, A23 and the DNS-chain / MX results (candidates #5, #9, #11, #12). The measurement is the same as Drafts A and B; §7 uses the IPv6-only client experiment (A23, completed 2026-09-22). This is the storyline with the most direct user-facing claim.
>
> Authors: [lsh], [krydom], [advisor] — The University of Tokyo. Target: IMC/PAM full paper; a shorter version fits TMA or a CoNEXT workshop.

---

## Abstract

Operators are beginning to run IPv6-only access networks with NAT64/DNS64 as the IPv4 escape hatch, and the question "how much of the web works over IPv6" is becoming operational rather than aspirational. The standard proxy — the share of top sites whose home page has an AAAA record — answers a different question. We measure three layers that all have to hold before an IPv6-only client renders a page: the DNS delegation chain must be resolvable without IPv4, every address the page depends on must be reachable over IPv6, and the resources that matter must load. Across the Tranco top-100k and the 10,000 most-visited sites in each of ten countries, measured from Japan with a real browser, we find that each layer removes users the previous one admitted. 24.6% of the ten-country domains cannot be resolved by an IPv6-only resolver at all, rising to 59.5% in Korea, where the authoritative name servers of Naver, Kakao, Gabia and Cafe24 have no AAAA records; 6.1% of sites that *do* have an AAAA record are unresolvable this way, an order of magnitude more than the 0.5% whose AAAA address refuses IPv6 connections. Of sites with an AAAA record, two thirds depend on at least one IPv4-only hostname, and for 70% of those the blocker is a script, stylesheet, document or XHR rather than an advertisement. Even sites that pass every test can fail at the address bar: 11.3% of *fully* IPv6-capable sites, and 22% in the US, publish no AAAA for the bare domain the user types, so an IPv6-only client cannot reach the redirect to `www`. Loading 6,000 sites from a client with IPv4 rejected closes the loop: 13% of sites the classification calls *fully* IPv6-capable do not load, almost all of them apex-trap sites; 99% of *partial* sites lose at least one resource and 93% lose a functional one, yet 98% keep their visible text, because what fails is advertising, tracking and bot-challenge instrumentation rather than content. Email, by contrast, is more IPv6-ready than the web (45% of MX hosts vs 31% of home pages), because it has been outsourced to two providers that deployed. We argue that IPv6 readiness must be reported per layer, and that the layer most often forgotten — a country's own authoritative DNS — is the one that no CDN can fix.

## 1 Introduction

The premise of the IPv6 transition was that content would follow users. Users have arrived: about 45% of Google's traffic and over 70% in India, Germany and France is IPv6. Operators of mobile and fixed access networks now run IPv6-only internally, translating to IPv4 at the edge; Apple has required IPv6-only compatibility of App Store applications since 2016; and several national regulators have set dates after which new services must be reachable over IPv6. In this setting the interesting question is no longer "what share of sites have deployed IPv6" but "what happens to a client that has only IPv6".

The usual measurement — does the domain have an AAAA record — is a necessary condition only. Thottungal Valapu and Heidemann [TVH25] showed that it is not sufficient even in DNS terms: 30% of the Tranco top-100k has an AAAA record for the home page but depends on at least one IPv4-only hostname. But their classification, like the AAAA proxy, stops at the DNS answer. It does not ask whether the DNS answer can be obtained over IPv6, whether the address answers, or whether the missing resource matters.

This paper measures a chain of four conditions for 280k websites across ten countries and the global top list, from a single dual-stack vantage point in Japan:

1. **Resolvability.** Starting from the root, can the site's landing hostname be resolved by a resolver that has only IPv6 — that is, does every zone in the delegation chain have at least one name server with an AAAA record? (§4)
2. **Reachability.** Does the AAAA address actually complete a TCP+TLS handshake over IPv6? (§5)
3. **Completeness.** Are the resources the page needs available over IPv6, and if not, do the missing ones matter? (§6, §7)
4. **Entry.** Can the user get to the page from the domain they type, given that most sites redirect the bare domain to `www` and the two may have different records? (§8)

We add a fifth condition that is not part of browsing but is part of "using the web": whether the domain can receive email over IPv6 (§9). Finally we load 6,000 sites from a client with IPv4 rejected at the kernel and compare what breaks with what the DNS-based labels predicted (§7).

Findings in one sentence each: authoritative DNS is the weakest layer and is a national problem, not a CDN problem; published AAAA records are honest; most *partial* is functional by resource type but the content still renders; the apex trap silently disables one in eight "fully IPv6" sites and is measured directly; and email got there first.

## 2 Related work

Non-binary classification and dependency analysis: [TVH25]; third-party concentration (Kashaf et al. IMC'20). IPv6 readiness of DNS infrastructure: Streibelt et al. (PAM 2023) measured the share of domains resolvable over IPv6-only and the role of glue; we extend to national top lists and connect the result to the web-layer classification of the same domains. HTTPS/SVCB records and the apex-CNAME problem: Zirngibl et al. (IMC 2023). IPv6-only client experience: Apple's App Store requirement and the NAT64/464XLAT literature (RFC 6877, RFC 8683); prior "IPv6-only browsing" studies were small-scale and pre-date the current CDN landscape. Crawler bias and soft failures on cloud vantage points: Zeber et al. (WWW 2020), Jueckstock et al. (WWW 2021).

## 3 Measurement

Common to all sections (full detail in Draft A §3): Playwright/Chromium loads of the home page plus five internal links; all requested hostnames resolved for A/AAAA via 8.8.8.8 with per-vantage caching; landing host after redirects used for the home-page label; a verdict ladder for loading failures; a residential second vantage in Japan with 94.7–97.9% agreement. Targets: the [TVH25] Tranco list (2024-10), a fresh Tranco list (2026-08), and CrUX-derived top-10,000 lists for Japan, China, Korea, the US, Germany, India, France, Italy, the UK and Russia (2026-07). Vantage: ConoHa VPS, Osaka, AS58791, native IPv6; 28 Aug – 6 Sep 2026. Our classifier reproduces the authors' labels exactly on their data.

**DNS chain (§4).** For every hostname observed on the ten-country lists (301,079) and every registrable domain (99,314), we walk the delegation top-down from the public suffix to the zone that holds the name, resolve each zone's NS set, and record whether at least one NS has an AAAA record. A zone with no AAAA-bearing NS is *blocking*. We do not check glue, so the result is an upper bound on resolvability. Retries and no caching of errors.

**Reachability (§5).** IPv6 TCP to port 443 plus TLS with SNI, for every AAAA hostname; repeated on a second day; sites reachable only over `http://` are excluded from the denominator.

**Categories and severity (§6).** VirusTotal academic API on all 229k third-party hostnames with EasyList/curated/token fallback; a blocker is *functional* if its resource type is script, XHR/fetch, stylesheet or document and its category is not advertising or analytics, *decorative* if all blockers are ads/analytics or image/pixel/font, *unknown* otherwise.

**IPv6-only client (§7).** 6,000 sites stratified by country (500 with home-page AAAA, 100 IPv4-only controls each), loaded twice back-to-back from the same VPS: dual-stack, then with all IPv4 traffic rejected for the browser's process group by netfilter. Per-resource load error and length of visible page text recorded. Controls must fail 100%.

**MX (§9).** MX lookup for every registrable domain; an MX host is IPv6-capable if it has an AAAA record.

## 4 Layer 1 — Can the name be resolved without IPv4?

**Table 1. Ten-country lists. "Unresolvable" = some zone in the delegation chain has no name server with an AAAA record.**

| Country | Home AAAA | Registrable domain unresolvable IPv6-only | Among sites with AAAA: unresolvable | Among *full* sites: a dependency unresolvable |
|---|---:|---:|---:|---:|
| Korea | 19.3% | 59.5% | 1.8% | 2.3% |
| Russia | 6.8% | 42.6% | 14.4% | 14.8% |
| Japan | 15.0% | 32.0% | 9.2% | 11.0% |
| USA | 38.2% | 15.1% | 8.0% | 8.5% |
| UK | 44.8% | 13.8% | 4.6% | 4.4% |
| China | 31.5% | 12.5% | 13.8% | 17.4% |
| All ten | 30.8% | 24.6% | 6.1% | 7.2% |

Three points.

**A country's DNS infrastructure can be IPv4-only.** Korea's 59.5% is produced by a handful of operators: the authoritative servers of Naver, Daum/Kakao, Gabia, Cafe24 and NAVER Cloud have no AAAA records, and between them they serve most Korean domains including `go.kr`. Russia's 42.6% comes from nic.ru, MTS and Beget; Japan's 32.0% from Sakura (`dns.ne.jp`) and Yahoo! JAPAN. These are not sites that lack IPv6; they are sites whose *name* cannot be obtained over IPv6. For Korea the two numbers are close to disjoint: the 19.3% of sites with AAAA are mostly on Cloudflare, whose name servers are dual-stack, while the 59.5% unresolvable are mostly domestic sites that would have been IPv4-only anyway. For Russia and China they overlap: 14% of sites *with* an AAAA record are unreachable to an IPv6-only resolver.

**Resolvability failures outnumber reachability failures by an order of magnitude.** Across the ten lists, 6.1% of AAAA sites cannot be resolved IPv6-only, against 0.5% whose AAAA address refuses an IPv6 connection (§5). A measurement that starts from a dual-stack resolver, as every AAAA survey does, never sees the larger of the two.

**Dependencies have the same problem.** 7.2% of *full* sites — sites whose every hostname has AAAA — depend on a hostname in a zone with IPv4-only name servers. The largest blocking zones on the dependency side are `ax-msedge.net` (Microsoft, 16.8k host–site pairs), `criteo.com` (14.8k), `naver.com`, `adnxs.com` and `twitter.com`; on the home-page side the largest is Imperva's WAF (`impervadns.net` / `incapdns.net`, 458 sites). (A22)

## 5 Layer 2 — Does the AAAA address answer?

Almost always. On the Tranco fixed cohort, 258 of the sites with a home-page AAAA (0.7%) fail the IPv6 TLS handshake from Japan on two days; at the hostname level the rate is ≤0.2%. The *full* rate under the reachability definition is 14.2% against 14.6% under the DNS definition.

The exception is China as seen from Japan: 251 sites, against 7–67 for every other country, and clustered by prefix — 33 of 52 sites on China Mobile's 2409:8c6a::/32, 50–85% on several China Telecom 240e:: blocks, 11–13% on CERNET. Outside China the only cluster is Timeweb in Russia (25 of 69). We cannot separate routing from filtering from one vantage; the prefix table is released for others to test from inside China (A1, A17).

## 6 Layer 3 — Does the page depend on IPv4?

Two thirds of sites with a home-page AAAA are *partial*: on the fresh Tranco cohort 15.7% *full* vs 30.0% *partial*; on the ten-country lists 10.1% vs 20.7%. The DNS-level label does not say whether the page is usable. We approximate severity from what the blocking resources are.

**Table 2. Partial sites by severity of the blocking set (share of partial sites).**

| Cohort | Functional | Decorative | Unknown | Functional partial as share of all successful sites |
|---|---:|---:|---:|---:|
| Tranco fixed | 70.8% | 20.3% | 8.9% | 20.8% |
| Tranco fresh | 69.9% | 20.7% | 9.3% | 21.0% |
| Ten countries | 68.8% | 20.2% | 11.1% | 14.2% |

Seven in ten *partial* sites load something an IPv6-only client cannot: a script, a stylesheet, a fetch, or a document from a non-advertising host. Among functional blockers the categories are security (36%: Cloudflare's challenge, hCaptcha), CDN and hosting (28%), first-party subdomains (25%) and social (14%). The single largest functional blocker on the web is `hagen.challenges.cloudflare.com`, the host serving Cloudflare's bot-challenge script: A record only, embedded as a `fetch` on 5,669 fresh-cohort sites, and the entry point `challenges.cloudflare.com` is dual-stack, so the site operator cannot see or fix the gap. Giving that hostname an AAAA record would move the global *full* rate from 15.7% to 22.0% (A10, A14).

A fifth of *partial* sites are blocked only by advertising, tracking pixels, fonts and images; for those the IPv6-only experience is a page with fewer ads. Treating social hosts as trackers (some, such as TikTok analytics and Reddit pixels, are) lowers the functional share by 5–8 points.

## 7 Does it actually break? The IPv6-only client

The 6,000-site sample (§3) was loaded dual-stack and, five hours later, with IPv4 rejected for the browser's process group; 5,850 sites loaded dual-stack and form the denominator. Name resolution remained dual-stack, so the DNS-chain failures of §4 are *additional* to everything in this section. The block is verified by the controls: 3.6% of IPv4-only sites loaded, all traceable to DNS changes between rounds or a `www.` fallback landing on an AAAA host (A23).

**Table 3. IPv6-only outcome by dual-stack label.**

| Dual-stack label | Sites | Main document loads | Of those: ≥1 resource fails | ≥1 functional resource fails | Median visible-text ratio | Text < 50% |
|---|---:|---:|---:|---:|---:|---:|
| Full | 1,459 | 87.0% | 8.5% | 6.1% | 1.00 | 0.3% |
| Partial | 3,361 | 76.7% | 98.6% | 93.4% | 1.00 | 2.2% |
| — functional | 1,736 loaded | | 99.5% | 99.5% | 1.00 | 2.5% |
| — decorative | 497 loaded | | 95.4% | 68.6% | 1.00 | 0.4% |
| — unknown | 346 loaded | | 98.6% | 98.3% | 1.00 | 3.0% |
| IPv4-only control | 1,030 | 3.6% | | | | |

**One in eight *full* sites does not load.** 87.0% of dual-stack *full* sites load IPv6-only; the failures are `ADDRESS_UNREACHABLE` on the main document. Splitting by the apex record isolates the cause: sites whose apex has an AAAA load 98.0% of the time, sites whose apex has none load 19.7%. This is Layer 4 (§8) observed rather than inferred. Per country, AAAA sites load IPv6-only 90.0% of the time in Korea, 87.5% in Russia, 83–85% in China and India, 79% in Japan, 74% in the UK and **64.8% in the US** — the country with the heaviest apex trap.

**Partial breaks by resource, not by content.** 98.6% of *partial* sites that load lose at least one resource, and 93.4% lose a script, stylesheet, XHR or document. The DNS labels predict this well in the forward direction: 89.9% of hosts that fail were predicted blockers; reverse coverage is 39.7% because a failed blocker's downstream requests are never issued, so DNS overestimates the number of failing hosts but not the number of failing sites. Yet the median ratio of visible text to the dual-stack load is exactly 1.00 and only 2.2% of *partial* sites lose more than half of it (Russia 4.0%, India 3.8%, France and Italy 0.4%). The hosts that actually fail most often are DoubleClick (548 sites), the Cloudflare challenge (489), Microsoft Clarity (310), Google Ads (192), TikTok analytics (144), Klaviyo, Trustpilot, Shopify's `monorail-edge`, Yahoo! JAPAN's `s.yimg.jp`, Twitter, Pinterest, Hotjar, LinkedIn — instrumentation around the content rather than the content.

**What the severity label is and is not.** The *functional* label of §6 is accurate about resources (99.5% of functional *partial* sites lose a functional resource) and somewhat over-inclusive (68.6% of *decorative* sites also do, because tracking scripts categorised as social or other count as functional). It is not a usability label: a page can lose its bot-challenge script, its analytics and its ad exchange and still show every word. Separating "an ad is missing" from "the login or checkout is missing" needs interaction-level tests — JavaScript errors, form submission, client-side navigation — which this experiment did not perform. On the evidence here, the IPv6-only web is largely readable and largely un-instrumented.

## 8 Layer 4 — Can the user get there from the address bar?

The classification, like [TVH25]'s, labels a site by the host it lands on after redirects, usually `www.example.com`. The user types `example.com`. If the apex has an A record but no AAAA — the old "apex cannot be a CNAME" problem that HTTPS/SVCB records exist to solve — an IPv6-only client never receives the redirect.

**Table 4. Apex has A but no AAAA (share of sites with that label, ten-country lists).**

| | USA | UK | France | Japan | Russia | All |
|---|---:|---:|---:|---:|---:|---:|
| Among *full* sites | 21.9% | 18.8% | 14.1% | 11.6% | 2.7% | 11.3% |
| Among *partial* sites | 37.1% | 30.9% | — | — | — | 24.9% |

One in nine sites the classification calls fully IPv6-capable, and one in five in the US, is unreachable to an IPv6-only user who types the domain. A different, region-specific case is the apex with no address at all: 17.9% of Japanese and 30.4% of Chinese *full* sites are `www`-only, which fails identically for IPv4 and IPv6 users and is therefore not an IPv6 problem, but does mean that eTLD+1-entry measurements undercount both. (A19, A20)

## 9 A different layer — email is more IPv6-ready than the web

For 81.8% of the ten-country domains that publish MX records, 45.0% have an IPv6-capable MX host, against 30.8% of home pages with AAAA. The US and UK are at 62%. The reason is outsourcing: most MX hosts are Google's and Microsoft's, both dual-stack. The exceptions are the countries with domestic email providers — China 13.0%, Korea 25.0%. This is the mirror image of §4: every layer that has been outsourced to a large US provider (web fronting, email) is IPv6-ready; every layer a country still runs itself (authoritative DNS, domestic hosting) is not (A22).

## 10 Discussion

**Report readiness per layer.** A single "IPv6 adoption" number for a country conflates four things with different owners. Korea illustrates it: 19% of its top sites have AAAA (mostly via Cloudflare), 60% of its domains cannot be resolved IPv6-only (domestic DNS operators), 25% of its MX hosts are IPv6-capable (domestic email), and its government domains are at 0.5%. No one number describes this.

**The forgotten layer is national.** CDNs can and do provide IPv6 for the HTTP layer of any site that enrols. They cannot provide it for the authoritative DNS of a domain registered with a domestic registrar and hosted on a domestic DNS operator. That layer is decided by a few companies per country — Gabia and Cafe24 in Korea, nic.ru in Russia, Sakura in Japan — and its failure removes the site for IPv6-only clients regardless of what the web layer did.

**What NAT64 hides.** Every failure in this paper is masked for users behind NAT64/DNS64, which is how IPv6-only networks are deployed today. Our numbers are therefore a measure of how far the web is from allowing operators to *turn NAT64 off*, and of what breaks when DNS64 synthesis is incomplete (it does not help a resolver that cannot reach the authoritative servers).

**Limitations.** No glue check (resolvability is an upper bound). Single vantage (Chinese reachability). Severity labels depend on third-party categorisation with known errors. The IPv6-only experiment uses process-level IPv4 rejection on a dual-stack host, not a native IPv6-only network, so name resolution is still dual-stack in that experiment and §4 is measured separately; the two rounds are five hours apart on one day; visible-text length is a coarse usability proxy that cannot see broken interactivity. Soft failures on a cloud vantage (39% of Chinese "successful" loads are non-2xx) affect the dependency sets of those sites.

## 11 Conclusion

Between "this domain has an AAAA record" and "an IPv6-only client can use this website" there are four conditions, and each one fails for a measurable and differently-owned share of the web: a quarter of national top domains at the DNS chain, a percent at the address, two thirds of the remainder at some dependency (nearly always a script, rarely the content), and one in eight of the survivors at the address bar. The layer that has advanced most is the one that was outsourced; the layer that has advanced least is the one each country still runs itself.

---

### Figure list

Drawn by `code/analysis/paper_figures.py` → `figures/paper_*.{pdf,png}` (2026-09-22) unless noted.

1. Funnel per country: resolvable IPv6-only → home AAAA → resolvable & reachable → full → apex OK — `figures/paper_funnel`.
2. Blocking zones: top-20 by sites blocked, coloured by country of operator — **not drawn yet** (needs operator-country labels for `blocking_zones.csv`).
3. Partial severity by country — **not drawn yet** (numbers in Table 2; per-country split in `summary_by_country.csv` columns `partial_functional/decorative/unknown`).
4. IPv6-only experiment: outcome by dual-stack label, per-country load rate, resource failures — `figures/paper_ipv6only`.
5. Apex trap by country — `figures/paper_apex_trap`.
6. Web vs MX IPv6 readiness dumbbell by country — `figures/paper_web_vs_mx`.
