# 谁在提供各国的 IPv6：origin ASN 视角（2026-08-28_jp-conoha_tranco100k-20241016）

> `code/analysis/asn_report.py`；IP→ASN = RouteViews RIB ipasn46_20260904.dat（最长前缀匹配 origin AS），AS 名称/注册国 = asnames.json。每站取首页主机第一个 A / AAAA。分母 = 成功站（含 www 回退）。

Cloudflare 单列（含美国站，便于与 A12 对照）；「本土」= AS 注册国 = 站点所属国（美国的 Google/Amazon、中国的 Alibaba/Tencent 算本土）；「其他全球 CDN·云」= 外来的 Google / Amazon / Akamai / Fastly / Microsoft / Alibaba / Tencent；其余外来 AS 归「其他外来」。HHI = AAAA 站 origin ASN 的赫芬达尔指数（×10000，越大越集中）。

## 1. 各国 AAAA 首页落在谁的 AS 上

| 国家 | 成功站 | AAAA 站 | 本土 AS | Cloudflare | 其他全球 CDN·云 | 其他外来 | HHI | IPv4-only 站本土 AS 占比 | 本土 AS 上的站 AAAA 率 | 外来 AS 上的站 AAAA 率 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tranco | 79234 | 35513 | 0.0 | 69.7 | 21.1 | 9.2 | 4848 | 0.0 |  | 44.8 |
| ALL | 79234 | 35513 | 0.0 | 69.7 | 21.1 | 9.2 | 4848 | 0.0 |  | 44.8 |

### 1b. AAAA 首页的 origin AS 注册国（全部站；对照全部成功站的 IPv4 origin AS 注册国）

| AS 注册国 | AAAA 站 | 占 AAAA 站 | 全部站（按 IPv4 AS） | 占全部站 |
|---|---:|---:|---:|---:|
| US | 30311 | 85.4% | 56236 | 71.0% |
| NL | 2445 | 6.9% | 3520 | 4.4% |
| DE | 555 | 1.6% | 2531 | 3.2% |
| SG | 242 | 0.7% | 1116 | 1.4% |
| CN | 239 | 0.7% | 1379 | 1.7% |
| FR | 212 | 0.6% | 1487 | 1.9% |
| RU | 161 | 0.5% | 3605 | 4.5% |
| SI | 139 | 0.4% | 34 | 0.0% |
| CY | 125 | 0.4% | 241 | 0.3% |
| GB | 122 | 0.3% | 716 | 0.9% |
| CZ | 97 | 0.3% | 353 | 0.4% |
| BR | 76 | 0.2% | 356 | 0.4% |

## 2. 各国 IPv6 提供者排名（AAAA 站的 origin ASN，前 10）

### Tranco（AAAA 站 35513）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 24449 | 68.8% | 68.8% |
| 2 | AS16509 | Amazon | US | 2544 | 7.2% | 76.0% |
| 3 | AS20940 | Akamai | NL | 2284 | 6.4% | 82.4% |
| 4 | AS54113 | Fastly | US | 975 | 2.7% | 85.2% |
| 5 | AS15169 | Google | US | 567 | 1.6% | 86.8% |
| 6 | AS8075 | Microsoft | US | 547 | 1.5% | 88.3% |
| 7 | AS209242 | Cloudflare | US | 318 | 0.9% | 89.2% |
| 8 | AS396982 | Google | US | 279 | 0.8% | 90.0% |
| 9 | AS24940 | Hetzner Online GmbH | DE | 255 | 0.7% | 90.7% |
| 10 | AS63949 | Akamai | SG | 161 | 0.5% | 91.2% |

## 3. 各国最大托管商（按首页 IPv4 origin ASN）与其 IPv6 开通率（前 10）

回答「哪些托管了很多站的商家没开 IPv6」。AAAA 率 = 该 ASN 上的站里首页有 AAAA 的比例（AAAA 可能由另一 AS 提供，如 CF 前置）。

### Tranco（成功站 79234）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 27723 | 35.0% | 86.1% |
| 2 | AS16509 | Amazon | US | 10935 | 13.8% | 23.4% |
| 3 | AS54113 | Fastly | US | 2877 | 3.6% | 33.6% |
| 4 | AS20940 | Akamai | NL | 2776 | 3.5% | 62.6% |
| 5 | AS209242 | Cloudflare | US | 2292 | 2.9% | 39.3% |
| 6 | AS396982 | Google | US | 1803 | 2.3% | 15.4% |
| 7 | AS16625 | Akamai | US | 1455 | 1.8% | 37.0% |
| 8 | AS8075 | Microsoft | US | 1454 | 1.8% | 37.8% |
| 9 | AS14618 | Amazon | US | 1411 | 1.8% | 3.2% |
| 10 | AS24940 | Hetzner Online GmbH | DE | 1128 | 1.4% | 23.0% |

## 4. 依赖侧：无 AAAA 的第三方主机按 origin ASN 汇总（前 10）

「涉及站」= 至少加载了一个该 ASN 上无 AAAA 第三方主机的成功站（粗口径，不套 classify 的功能性规则，含 IPv4-only 站）；「其中 partial 站」= 这些站里首页有 AAAA 但被拖成 partial 的（该 ASN 是其阻塞者之一）。

### Tranco（成功站 79234，partial 23786）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2859 | 24021 | 12628 | 53.1% |
| 2 | AS16509 | Amazon | US | 15970 | 28651 | 12313 | 51.8% |
| 3 | AS15169 | Google | US | 2440 | 20876 | 9056 | 38.1% |
| 4 | AS54113 | Fastly | US | 1801 | 15563 | 6784 | 28.5% |
| 5 | AS396982 | Google | US | 3640 | 16341 | 6690 | 28.1% |
| 6 | AS8075 | Microsoft | US | 1310 | 13790 | 6189 | 26.0% |
| 7 | AS14618 | Amazon | US | 3437 | 11855 | 5239 | 22.0% |
| 8 | AS20940 | Akamai | NL | 1118 | 9470 | 3694 | 15.5% |
| 9 | AS16276 | OVH SAS | FR | 1035 | 7572 | 3513 | 14.8% |
| 10 | AS16625 | Akamai | US | 894 | 8289 | 3451 | 14.5% |

图：`figures/asn_providers_2026-08-28_jp-conoha_tranco100k-20241016.pdf|png`（(a) 各国 AAAA 首页按提供者类型构成；(b) 本土 AS vs 外来 AS 上的站的 AAAA 率）。

