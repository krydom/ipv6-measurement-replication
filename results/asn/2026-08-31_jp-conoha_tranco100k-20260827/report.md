# 谁在提供各国的 IPv6：origin ASN 视角（2026-08-31_jp-conoha_tranco100k-20260827）

> `code/analysis/asn_report.py`；IP→ASN = RouteViews RIB ipasn46_20260904.dat（最长前缀匹配 origin AS），AS 名称/注册国 = asnames.json。每站取首页主机第一个 A / AAAA。分母 = 成功站（含 www 回退）。

Cloudflare 单列（含美国站，便于与 A12 对照）；「本土」= AS 注册国 = 站点所属国（美国的 Google/Amazon、中国的 Alibaba/Tencent 算本土）；「其他全球 CDN·云」= 外来的 Google / Amazon / Akamai / Fastly / Microsoft / Alibaba / Tencent；其余外来 AS 归「其他外来」。HHI = AAAA 站 origin ASN 的赫芬达尔指数（×10000，越大越集中）。

## 1. 各国 AAAA 首页落在谁的 AS 上

| 国家 | 成功站 | AAAA 站 | 本土 AS | Cloudflare | 其他全球 CDN·云 | 其他外来 | HHI | IPv4-only 站本土 AS 占比 | 本土 AS 上的站 AAAA 率 | 外来 AS 上的站 AAAA 率 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tranco2026 | 80039 | 37363 | 0.0 | 71.2 | 18.8 | 10.0 | 5066 | 0.0 |  | 46.7 |
| ALL | 80039 | 37363 | 0.0 | 71.2 | 18.8 | 10.0 | 5066 | 0.0 |  | 46.7 |

### 1b. AAAA 首页的 origin AS 注册国（全部站；对照全部成功站的 IPv4 origin AS 注册国）

| AS 注册国 | AAAA 站 | 占 AAAA 站 | 全部站（按 IPv4 AS） | 占全部站 |
|---|---:|---:|---:|---:|
| US | 31940 | 85.5% | 56268 | 70.3% |
| NL | 2319 | 6.2% | 3435 | 4.3% |
| DE | 768 | 2.1% | 2748 | 3.4% |
| CN | 271 | 0.7% | 1968 | 2.5% |
| FR | 245 | 0.7% | 1610 | 2.0% |
| RU | 180 | 0.5% | 3542 | 4.4% |
| SI | 164 | 0.4% | 39 | 0.0% |
| SG | 156 | 0.4% | 676 | 0.8% |
| CY | 155 | 0.4% | 309 | 0.4% |
| GB | 125 | 0.3% | 796 | 1.0% |
| CZ | 115 | 0.3% | 378 | 0.5% |
| BR | 79 | 0.2% | 349 | 0.4% |

## 2. 各国 IPv6 提供者排名（AAAA 站的 origin ASN，前 10）

### Tranco2026（AAAA 站 37363）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 26357 | 70.5% | 70.5% |
| 2 | AS16509 | Amazon | US | 2514 | 6.7% | 77.3% |
| 3 | AS20940 | Akamai | NL | 2099 | 5.6% | 82.9% |
| 4 | AS54113 | Fastly | US | 927 | 2.5% | 85.4% |
| 5 | AS15169 | Google | US | 543 | 1.5% | 86.8% |
| 6 | AS8075 | Microsoft | US | 477 | 1.3% | 88.1% |
| 7 | AS24940 | Hetzner Online GmbH | DE | 379 | 1.0% | 89.1% |
| 8 | AS209242 | Cloudflare | US | 250 | 0.7% | 89.8% |
| 9 | AS396982 | Google | US | 202 | 0.5% | 90.3% |
| 10 | AS16276 | OVH SAS | FR | 166 | 0.4% | 90.8% |

## 3. 各国最大托管商（按首页 IPv4 origin ASN）与其 IPv6 开通率（前 10）

回答「哪些托管了很多站的商家没开 IPv6」。AAAA 率 = 该 ASN 上的站里首页有 AAAA 的比例（AAAA 可能由另一 AS 提供，如 CF 前置）。

### Tranco2026（成功站 80039）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 29705 | 37.1% | 86.9% |
| 2 | AS16509 | Amazon | US | 10520 | 13.1% | 23.9% |
| 3 | AS54113 | Fastly | US | 2652 | 3.3% | 34.4% |
| 4 | AS20940 | Akamai | NL | 2587 | 3.2% | 61.3% |
| 5 | AS209242 | Cloudflare | US | 2027 | 2.5% | 39.2% |
| 6 | AS396982 | Google | US | 1404 | 1.8% | 14.4% |
| 7 | AS16625 | Akamai | US | 1377 | 1.7% | 38.0% |
| 8 | AS8075 | Microsoft | US | 1371 | 1.7% | 35.4% |
| 9 | AS24940 | Hetzner Online GmbH | DE | 1244 | 1.6% | 30.9% |
| 10 | AS14618 | Amazon | US | 1217 | 1.5% | 4.1% |

## 4. 依赖侧：无 AAAA 的第三方主机按 origin ASN 汇总（前 10）

「涉及站」= 至少加载了一个该 ASN 上无 AAAA 第三方主机的成功站（粗口径，不套 classify 的功能性规则，含 IPv4-only 站）；「其中 partial 站」= 这些站里首页有 AAAA 但被拖成 partial 的（该 ASN 是其阻塞者之一）。

### Tranco2026（成功站 80039，partial 24606）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2672 | 23546 | 12830 | 52.1% |
| 2 | AS16509 | Amazon | US | 15373 | 26800 | 11714 | 47.6% |
| 3 | AS15169 | Google | US | 2224 | 19622 | 8635 | 35.1% |
| 4 | AS54113 | Fastly | US | 1695 | 14621 | 6481 | 26.3% |
| 5 | AS396982 | Google | US | 3379 | 14740 | 6203 | 25.2% |
| 6 | AS8075 | Microsoft | US | 1283 | 13180 | 6032 | 24.5% |
| 7 | AS14618 | Amazon | US | 3078 | 10685 | 4867 | 19.8% |
| 8 | AS20940 | Akamai | NL | 1068 | 8890 | 3586 | 14.6% |
| 9 | AS16276 | OVH SAS | FR | 1025 | 6824 | 3241 | 13.2% |
| 10 | AS16625 | Akamai | US | 779 | 7504 | 3152 | 12.8% |

图：`figures/asn_providers_2026-08-31_jp-conoha_tranco100k-20260827.pdf|png`（(a) 各国 AAAA 首页按提供者类型构成；(b) 本土 AS vs 外来 AS 上的站的 AAAA 率）。

