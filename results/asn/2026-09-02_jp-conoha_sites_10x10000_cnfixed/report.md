# 谁在提供各国的 IPv6：origin ASN 视角（2026-09-02_jp-conoha_sites_10x10000_cnfixed）

> `code/analysis/asn_report.py`；IP→ASN = RouteViews RIB ipasn46_20260904.dat（最长前缀匹配 origin AS），AS 名称/注册国 = asnames.json。每站取首页主机第一个 A / AAAA。分母 = 成功站（含 www 回退）。

Cloudflare 单列（含美国站，便于与 A12 对照）；「本土」= AS 注册国 = 站点所属国（美国的 Google/Amazon、中国的 Alibaba/Tencent 算本土）；「其他全球 CDN·云」= 外来的 Google / Amazon / Akamai / Fastly / Microsoft / Alibaba / Tencent；其余外来 AS 归「其他外来」。HHI = AAAA 站 origin ASN 的赫芬达尔指数（×10000，越大越集中）。

## 1. 各国 AAAA 首页落在谁的 AS 上

| 国家 | 成功站 | AAAA 站 | 本土 AS | Cloudflare | 其他全球 CDN·云 | 其他外来 | HHI | IPv4-only 站本土 AS 占比 | 本土 AS 上的站 AAAA 率 | 外来 AS 上的站 AAAA 率 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Japan | 9914 | 1489 | 6.5 | 53.6 | 38.5 | 1.3 | 3561 | 49.0 | 2.3 | 24.5 |
| China | 9014 | 3036 | 56.0 | 31.3 | 5.3 | 7.4 | 1241 | 73.3 | 27.5 | 46.2 |
| Korea | 9920 | 1913 | 0.0 | 88.1 | 8.7 | 3.2 | 7783 | 64.9 | 0.0 | 40.4 |
| USA | 9985 | 3810 | 20.3 | 72.4 | 6.7 | 0.5 | 5001 | 73.4 | 15.8 | 64.3 |
| Germany | 10004 | 4019 | 26.3 | 54.1 | 14.9 | 4.8 | 3094 | 61.3 | 22.4 | 56.1 |
| India | 9957 | 4029 | 0.9 | 65.9 | 22.3 | 10.9 | 4653 | 26.5 | 2.3 | 47.8 |
| France | 9998 | 3826 | 11.7 | 71.3 | 11.5 | 5.5 | 5132 | 59.7 | 10.9 | 57.6 |
| Italy | 9990 | 3351 | 10.4 | 70.3 | 12.9 | 6.4 | 5033 | 40.4 | 11.5 | 43.1 |
| UK | 10003 | 4482 | 1.1 | 79.3 | 17.1 | 2.6 | 6239 | 16.4 | 6.5 | 48.9 |
| Russia | 9982 | 682 | 44.1 | 45.9 | 1.2 | 8.8 | 2314 | 84.5 | 3.8 | 20.6 |
| ALL | 98767 | 30637 | 15.7 | 65.2 | 14.0 | 5.1 | 4254 | 56.7 | 11.2 | 46.6 |

### 1b. AAAA 首页的 origin AS 注册国（全部站；对照全部成功站的 IPv4 origin AS 注册国）

| AS 注册国 | AAAA 站 | 占 AAAA 站 | 全部站（按 IPv4 AS） | 占全部站 |
|---|---:|---:|---:|---:|
| US | 23889 | 78.0% | 50622 | 51.3% |
| CN | 1703 | 5.6% | 6122 | 6.2% |
| NL | 1265 | 4.1% | 2084 | 2.1% |
| DE | 1258 | 4.1% | 6064 | 6.1% |
| FR | 549 | 1.8% | 5091 | 5.2% |
| CY | 480 | 1.6% | 800 | 0.8% |
| IT | 352 | 1.1% | 3060 | 3.1% |
| RU | 301 | 1.0% | 8181 | 8.3% |
| SG | 122 | 0.4% | 977 | 1.0% |
| SI | 106 | 0.3% | 14 | 0.0% |
| CA | 100 | 0.3% | 421 | 0.4% |
| JP | 98 | 0.3% | 4329 | 4.4% |

## 2. 各国 IPv6 提供者排名（AAAA 站的 origin ASN，前 12）

### Japan（AAAA 站 1489）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 787 | 52.9% | 52.9% |
| 2 | AS16509 | Amazon | US | 399 | 26.8% | 79.7% |
| 3 | AS20940 | Akamai | NL | 88 | 5.9% | 85.6% |
| 4 | AS54113 | Fastly | US | 29 | 1.9% | 87.5% |
| 5 | AS24282 | KAGOYA JAPAN Inc. | JP | 24 | 1.6% | 89.1% |
| 6 | AS8075 | Microsoft | US | 23 | 1.5% | 90.7% |
| 7 | AS15169 | Google | US | 19 | 1.3% | 91.9% |
| 8 | AS396982 | Google | US | 13 | 0.9% | 92.8% |
| 9 | AS2497 | Internet Initiative Japan Inc. | JP | 11 | 0.7% | 93.6% |
| 10 | AS209242 | Cloudflare | US | 11 | 0.7% | 94.3% |
| 11 | AS9370 | SAKURA Internet Inc. | JP | 10 | 0.7% | 95.0% |
| 12 | AS9371 | SAKURA Internet Inc. | JP | 10 | 0.7% | 95.6% |

### China（AAAA 站 3036）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 950 | 31.3% | 31.3% |
| 2 | AS4134 | No.31,Jin-rong Street | CN | 306 | 10.1% | 41.4% |
| 3 | AS4837 | CHINA UNICOM China169 Backbone | CN | 272 | 9.0% | 50.3% |
| 4 | AS37963 | Alibaba | CN | 124 | 4.1% | 54.4% |
| 5 | AS4538 | China Education and Research Network Center | CN | 107 | 3.5% | 57.9% |
| 6 | AS54994 | Meteverse Limited. | CA | 98 | 3.2% | 61.2% |
| 7 | AS9808 | China Mobile Communications Group Co., Ltd. | CN | 91 | 3.0% | 64.2% |
| 8 | AS20940 | Akamai | NL | 69 | 2.3% | 66.4% |
| 9 | AS138407 | The Internet Data Center of Guizhou Mobile Commu | CN | 57 | 1.9% | 68.3% |
| 10 | AS23910 | China Next Generation Internet CERNET2 | CN | 56 | 1.8% | 70.2% |
| 11 | AS139341 | ACE | SG | 53 | 1.7% | 71.9% |
| 12 | AS16509 | Amazon | US | 50 | 1.6% | 73.6% |

### Korea（AAAA 站 1913）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 1684 | 88.0% | 88.0% |
| 2 | AS16509 | Amazon | US | 101 | 5.3% | 93.3% |
| 3 | AS20940 | Akamai | NL | 30 | 1.6% | 94.9% |
| 4 | AS200325 | BUNNYWAY, informacijske storitve d.o.o. | SI | 23 | 1.2% | 96.1% |
| 5 | AS62041 | Telegram Messenger Inc | VG | 17 | 0.9% | 97.0% |
| 6 | AS15169 | Google | US | 15 | 0.8% | 97.8% |
| 7 | AS47583 | Hostinger International Limited | CY | 13 | 0.7% | 98.4% |
| 8 | AS8075 | Microsoft | US | 10 | 0.5% | 99.0% |
| 9 | AS54113 | Fastly | US | 7 | 0.4% | 99.3% |
| 10 | AS20473 | The Constant Company, LLC | US | 2 | 0.1% | 99.4% |
| 11 | AS396982 | Google | US | 2 | 0.1% | 99.5% |
| 12 | AS63949 | Akamai | SG | 2 | 0.1% | 99.6% |

### USA（AAAA 站 3810）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2650 | 69.6% | 69.6% |
| 2 | AS16509 | Amazon | US | 304 | 8.0% | 77.5% |
| 3 | AS20940 | Akamai | NL | 250 | 6.6% | 84.1% |
| 4 | AS54113 | Fastly | US | 222 | 5.8% | 89.9% |
| 5 | AS8075 | Microsoft | US | 139 | 3.6% | 93.6% |
| 6 | AS209242 | Cloudflare | US | 109 | 2.9% | 96.4% |
| 7 | AS15169 | Google | US | 21 | 0.6% | 97.0% |
| 8 | AS19551 | Incapsula Inc | US | 15 | 0.4% | 97.4% |
| 9 | AS2635 | Automattic, Inc | US | 11 | 0.3% | 97.7% |
| 10 | AS14618 | Amazon | US | 9 | 0.2% | 97.9% |
| 11 | AS396982 | Google | US | 8 | 0.2% | 98.1% |
| 12 | AS63949 | Akamai | SG | 7 | 0.2% | 98.3% |

### Germany（AAAA 站 4019）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2160 | 53.7% | 53.7% |
| 2 | AS24940 | Hetzner Online GmbH | DE | 421 | 10.5% | 64.2% |
| 3 | AS16509 | Amazon | US | 281 | 7.0% | 71.2% |
| 4 | AS20940 | Akamai | NL | 208 | 5.2% | 76.4% |
| 5 | AS8560 | IONOS SE | DE | 111 | 2.8% | 79.1% |
| 6 | AS8075 | Microsoft | US | 57 | 1.4% | 80.6% |
| 7 | AS47447 | 23M GmbH | DE | 48 | 1.2% | 81.8% |
| 8 | AS34762 | Combell NV | BE | 40 | 1.0% | 82.8% |
| 9 | AS197540 | netcup GmbH | DE | 39 | 1.0% | 83.7% |
| 10 | AS21499 | Host Europe GmbH | DE | 38 | 0.9% | 84.7% |
| 11 | AS6724 | Strato GmbH | DE | 37 | 0.9% | 85.6% |
| 12 | AS20546 | SOPRADO GmbH | DE | 36 | 0.9% | 86.5% |

### India（AAAA 站 4029）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2646 | 65.7% | 65.7% |
| 2 | AS16509 | Amazon | US | 607 | 15.1% | 80.7% |
| 3 | AS47583 | Hostinger International Limited | CY | 388 | 9.6% | 90.4% |
| 4 | AS20940 | Akamai | NL | 162 | 4.0% | 94.4% |
| 5 | AS15169 | Google | US | 67 | 1.7% | 96.1% |
| 6 | AS54113 | Fastly | US | 24 | 0.6% | 96.6% |
| 7 | AS8075 | Microsoft | US | 19 | 0.5% | 97.1% |
| 8 | AS48254 | 20i Limited | GB | 11 | 0.3% | 97.4% |
| 9 | AS396982 | Google | US | 10 | 0.2% | 97.6% |
| 10 | AS209242 | Cloudflare | US | 9 | 0.2% | 97.9% |
| 11 | AS63949 | Akamai | SG | 7 | 0.2% | 98.0% |
| 12 | AS38185 | CDAC Noida, India | IN | 6 | 0.1% | 98.2% |

### France（AAAA 站 3826）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2712 | 70.9% | 70.9% |
| 2 | AS16276 | OVH SAS | FR | 298 | 7.8% | 78.7% |
| 3 | AS16509 | Amazon | US | 176 | 4.6% | 83.3% |
| 4 | AS20940 | Akamai | NL | 155 | 4.1% | 87.3% |
| 5 | AS29222 | Infomaniak Network SA | CH | 69 | 1.8% | 89.1% |
| 6 | AS54113 | Fastly | US | 48 | 1.3% | 90.4% |
| 7 | AS8075 | Microsoft | US | 39 | 1.0% | 91.4% |
| 8 | AS8560 | IONOS SE | DE | 39 | 1.0% | 92.4% |
| 9 | AS60362 | alwaysdata SARL | FR | 32 | 0.8% | 93.3% |
| 10 | AS47583 | Hostinger International Limited | CY | 29 | 0.8% | 94.0% |
| 11 | AS12876 | Scaleway SAS | FR | 17 | 0.4% | 94.5% |
| 12 | AS203476 | GANDI SAS | FR | 16 | 0.4% | 94.9% |

### Italy（AAAA 站 3351）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2345 | 70.0% | 70.0% |
| 2 | AS31034 | Aruba S.p.A. | IT | 289 | 8.6% | 78.6% |
| 3 | AS16509 | Amazon | US | 210 | 6.3% | 84.9% |
| 4 | AS20940 | Akamai | NL | 115 | 3.4% | 88.3% |
| 5 | AS16276 | OVH SAS | FR | 66 | 2.0% | 90.3% |
| 6 | AS8075 | Microsoft | US | 51 | 1.5% | 91.8% |
| 7 | AS24940 | Hetzner Online GmbH | DE | 46 | 1.4% | 93.2% |
| 8 | AS54113 | Fastly | US | 27 | 0.8% | 94.0% |
| 9 | AS47583 | Hostinger International Limited | CY | 27 | 0.8% | 94.8% |
| 10 | AS52030 | Server Plan S.r.l. | IT | 19 | 0.6% | 95.3% |
| 11 | AS12637 | SEEWEB s.r.l. | IT | 16 | 0.5% | 95.8% |
| 12 | AS396982 | Google | US | 15 | 0.4% | 96.3% |

### UK（AAAA 站 4482）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 3518 | 78.5% | 78.5% |
| 2 | AS16509 | Amazon | US | 294 | 6.6% | 85.1% |
| 3 | AS8075 | Microsoft | US | 185 | 4.1% | 89.2% |
| 4 | AS20940 | Akamai | NL | 141 | 3.1% | 92.3% |
| 5 | AS54113 | Fastly | US | 109 | 2.4% | 94.8% |
| 6 | AS209242 | Cloudflare | US | 34 | 0.8% | 95.5% |
| 7 | AS8560 | IONOS SE | DE | 32 | 0.7% | 96.2% |
| 8 | AS15169 | Google | US | 25 | 0.6% | 96.8% |
| 9 | AS48254 | 20i Limited | GB | 17 | 0.4% | 97.2% |
| 10 | AS200325 | BUNNYWAY, informacijske storitve d.o.o. | SI | 12 | 0.3% | 97.4% |
| 11 | AS60606 | PRO-ZETA a.s. | CZ | 12 | 0.3% | 97.7% |
| 12 | AS24940 | Hetzner Online GmbH | DE | 8 | 0.2% | 97.9% |

### Russia（AAAA 站 682）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 303 | 44.4% | 44.4% |
| 2 | AS197695 | "Domain names registrar REG.RU", Ltd | RU | 91 | 13.3% | 57.8% |
| 3 | AS9123 | JSC "TIMEWEB" | RU | 76 | 11.1% | 68.9% |
| 4 | AS25532 | LLC "MASTERHOST" | RU | 25 | 3.7% | 72.6% |
| 5 | AS13238 | YANDEX LLC | RU | 14 | 2.1% | 74.6% |
| 6 | AS50340 | JSC Selectel | RU | 14 | 2.1% | 76.7% |
| 7 | AS35278 | SPRINTHOST.RU LLC | RU | 12 | 1.8% | 78.4% |
| 8 | AS24940 | Hetzner Online GmbH | DE | 10 | 1.5% | 79.9% |
| 9 | AS210079 | EuroByte LLC | RU | 10 | 1.5% | 81.4% |
| 10 | AS209242 | Cloudflare | US | 10 | 1.5% | 82.8% |
| 11 | AS29182 | JSC IOT | RU | 7 | 1.0% | 83.9% |
| 12 | ASNone | (unrouted) |  | 5 | 0.7% | 84.6% |

## 3. 各国最大托管商（按首页 IPv4 origin ASN）与其 IPv6 开通率（前 12）

回答「哪些托管了很多站的商家没开 IPv6」。AAAA 率 = 该 ASN 上的站里首页有 AAAA 的比例（AAAA 可能由另一 AS 提供，如 CF 前置）。

### Japan（成功站 9914）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 3258 | 32.9% | 12.2% |
| 2 | AS13335 | Cloudflare | US | 1080 | 10.9% | 72.3% |
| 3 | AS131965 | Xserver Inc. | JP | 693 | 7.0% | 0.0% |
| 4 | AS7684 | SAKURA Internet Inc. | JP | 412 | 4.2% | 1.9% |
| 5 | AS4694 | IDC Frontier Inc. | JP | 282 | 2.8% | 0.0% |
| 6 | AS7506 | GMO Internet, Inc. | JP | 278 | 2.8% | 1.8% |
| 7 | AS9371 | SAKURA Internet Inc. | JP | 255 | 2.6% | 3.9% |
| 8 | AS9370 | SAKURA Internet Inc. | JP | 250 | 2.5% | 4.0% |
| 9 | AS2497 | Internet Initiative Japan Inc. | JP | 249 | 2.5% | 4.4% |
| 10 | AS20940 | Akamai | NL | 237 | 2.4% | 27.4% |
| 11 | AS396982 | Google | US | 194 | 2.0% | 6.7% |
| 12 | AS4713 | NTT DOCOMO BUSINESS,Inc. | JP | 192 | 1.9% | 0.0% |

### China（成功站 9014）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS37963 | Alibaba | CN | 1608 | 17.8% | 7.5% |
| 2 | AS13335 | Cloudflare | US | 1076 | 11.9% | 88.2% |
| 3 | AS4134 | No.31,Jin-rong Street | CN | 727 | 8.1% | 52.0% |
| 4 | AS4837 | CHINA UNICOM China169 Backbone | CN | 546 | 6.1% | 44.0% |
| 5 | AS45090 | Tencent | CN | 324 | 3.6% | 6.8% |
| 6 | AS4538 | China Education and Research Network Center | CN | 286 | 3.2% | 71.3% |
| 7 | AS54994 | Meteverse Limited. | CA | 227 | 2.5% | 41.9% |
| 8 | AS24429 | Alibaba | CN | 213 | 2.4% | 19.7% |
| 9 | AS139341 | ACE | SG | 179 | 2.0% | 29.6% |
| 10 | AS16509 | Amazon | US | 174 | 1.9% | 27.6% |
| 11 | AS4808 | China Unicom Beijing Province Network | CN | 169 | 1.9% | 21.3% |
| 12 | ASNone | (unrouted) |  | 167 | 1.9% | 29.3% |

### Korea（成功站 9920）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS4766 | Korea Telecom | KR | 2163 | 21.8% | 0.0% |
| 2 | AS13335 | Cloudflare | US | 1937 | 19.5% | 86.7% |
| 3 | AS16509 | Amazon | US | 1563 | 15.8% | 6.5% |
| 4 | AS9318 | SK Broadband Co Ltd | KR | 747 | 7.5% | 0.0% |
| 5 | AS3786 | LG DACOM Corporation | KR | 523 | 5.3% | 0.2% |
| 6 | AS135354 | NAVER BUSINESS PLATFORM ASIA PACIFIC PTE. LTD. | SG | 438 | 4.4% | 0.0% |
| 7 | AS17841 | NATIONAL INFORMATION RESOURCES SERVICE | KR | 274 | 2.8% | 0.4% |
| 8 | AS9286 | KINX | KR | 196 | 2.0% | 0.0% |
| 9 | AS45974 | NHNCLOUD | KR | 195 | 2.0% | 0.0% |
| 10 | AS38700 | SMILESERV | KR | 141 | 1.4% | 0.0% |
| 11 | AS8075 | Microsoft | US | 102 | 1.0% | 9.8% |
| 12 | AS396982 | Google | US | 65 | 0.7% | 3.1% |

### USA（成功站 9985）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 3236 | 32.4% | 76.9% |
| 2 | AS16509 | Amazon | US | 1345 | 13.5% | 22.5% |
| 3 | AS209242 | Cloudflare | US | 829 | 8.3% | 32.7% |
| 4 | AS8075 | Microsoft | US | 624 | 6.2% | 22.6% |
| 5 | AS14618 | Amazon | US | 521 | 5.2% | 2.3% |
| 6 | AS54113 | Fastly | US | 506 | 5.1% | 43.3% |
| 7 | AS20940 | Akamai | NL | 281 | 2.8% | 61.9% |
| 8 | AS19551 | Incapsula Inc | US | 262 | 2.6% | 5.7% |
| 9 | AS396982 | Google | US | 260 | 2.6% | 3.1% |
| 10 | AS16625 | Akamai | US | 167 | 1.7% | 45.5% |
| 11 | AS2635 | Automattic, Inc | US | 92 | 0.9% | 12.0% |
| 12 | AS14061 | DigitalOcean, LLC | US | 78 | 0.8% | 1.3% |

### Germany（成功站 10004）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2758 | 27.6% | 77.0% |
| 2 | AS24940 | Hetzner Online GmbH | DE | 1402 | 14.0% | 30.0% |
| 3 | AS16509 | Amazon | US | 863 | 8.6% | 32.4% |
| 4 | AS8560 | IONOS SE | DE | 261 | 2.6% | 42.9% |
| 5 | AS34788 | Neue Medien Muennich GmbH | DE | 243 | 2.4% | 0.0% |
| 6 | AS20940 | Akamai | NL | 231 | 2.3% | 70.6% |
| 7 | AS8075 | Microsoft | US | 168 | 1.7% | 33.9% |
| 8 | AS680 | Verein zur Foerderung eines Deutschen Forschungs | DE | 159 | 1.6% | 18.2% |
| 9 | AS15817 | Robert Meyer trading as "Mittwald CM Service Gmb | DE | 144 | 1.4% | 17.4% |
| 10 | AS396982 | Google | US | 143 | 1.4% | 14.7% |
| 11 | AS15790 | Finanz Informatik GmbH & Co. KG | DE | 132 | 1.3% | 0.0% |
| 12 | AS47447 | 23M GmbH | DE | 130 | 1.3% | 36.2% |

### India（成功站 9957）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 3199 | 32.1% | 81.8% |
| 2 | AS16509 | Amazon | US | 2195 | 22.0% | 27.7% |
| 3 | AS47583 | Hostinger International Limited | CY | 587 | 5.9% | 66.1% |
| 4 | AS4758 | National Informatics Centre | IN | 284 | 2.9% | 1.8% |
| 5 | AS8075 | Microsoft | US | 262 | 2.6% | 7.3% |
| 6 | AS26496 | GoDaddy.com, LLC | US | 185 | 1.9% | 0.0% |
| 7 | AS396982 | Google | US | 172 | 1.7% | 5.2% |
| 8 | AS14061 | DigitalOcean, LLC | US | 170 | 1.7% | 3.5% |
| 9 | AS20940 | Akamai | NL | 146 | 1.5% | 83.6% |
| 10 | AS18229 | CtrlS | IN | 101 | 1.0% | 4.0% |
| 11 | AS31898 | Oracle Corporation | US | 87 | 0.9% | 0.0% |
| 12 | AS209242 | Cloudflare | US | 83 | 0.8% | 45.8% |

### France（成功站 9998）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 3243 | 32.4% | 81.9% |
| 2 | AS16276 | OVH SAS | FR | 2150 | 21.5% | 13.9% |
| 3 | AS16509 | Amazon | US | 742 | 7.4% | 23.6% |
| 4 | AS12876 | Scaleway SAS | FR | 255 | 2.6% | 7.5% |
| 5 | AS50474 | O2SWITCH SAS | FR | 213 | 2.1% | 0.0% |
| 6 | AS20940 | Akamai | NL | 194 | 1.9% | 71.6% |
| 7 | AS396982 | Google | US | 176 | 1.8% | 4.5% |
| 8 | AS8075 | Microsoft | US | 174 | 1.7% | 22.4% |
| 9 | AS54113 | Fastly | US | 156 | 1.6% | 30.8% |
| 10 | AS29222 | Infomaniak Network SA | CH | 125 | 1.3% | 54.4% |
| 11 | AS209242 | Cloudflare | US | 105 | 1.1% | 66.7% |
| 12 | AS2200 | Renater | FR | 93 | 0.9% | 6.5% |

### Italy（成功站 9990）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2881 | 28.8% | 80.7% |
| 2 | AS31034 | Aruba S.p.A. | IT | 1048 | 10.5% | 27.6% |
| 3 | AS16509 | Amazon | US | 996 | 10.0% | 21.0% |
| 4 | AS16276 | OVH SAS | FR | 458 | 4.6% | 14.6% |
| 5 | AS24940 | Hetzner Online GmbH | DE | 435 | 4.4% | 10.3% |
| 6 | AS52030 | Server Plan S.r.l. | IT | 301 | 3.0% | 6.3% |
| 7 | AS396982 | Google | US | 266 | 2.7% | 5.6% |
| 8 | AS8075 | Microsoft | US | 231 | 2.3% | 22.1% |
| 9 | AS20940 | Akamai | NL | 229 | 2.3% | 43.2% |
| 10 | AS43515 | Google | IE | 192 | 1.9% | 0.0% |
| 11 | AS12637 | SEEWEB s.r.l. | IT | 147 | 1.5% | 11.6% |
| 12 | AS12874 | Fastweb SpA | IT | 140 | 1.4% | 0.0% |

### UK（成功站 10003）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 4421 | 44.2% | 78.0% |
| 2 | AS16509 | Amazon | US | 1478 | 14.8% | 20.0% |
| 3 | AS8075 | Microsoft | US | 801 | 8.0% | 23.5% |
| 4 | AS209242 | Cloudflare | US | 313 | 3.1% | 31.3% |
| 5 | AS54113 | Fastly | US | 258 | 2.6% | 41.9% |
| 6 | AS20940 | Akamai | NL | 175 | 1.7% | 66.3% |
| 7 | AS396982 | Google | US | 166 | 1.7% | 2.4% |
| 8 | AS14061 | DigitalOcean, LLC | US | 152 | 1.5% | 2.0% |
| 9 | AS19551 | Incapsula Inc | US | 149 | 1.5% | 1.3% |
| 10 | AS8560 | IONOS SE | DE | 148 | 1.5% | 20.3% |
| 11 | AS16625 | Akamai | US | 83 | 0.8% | 30.1% |
| 12 | AS12488 | Krystal Hosting Ltd | GB | 83 | 0.8% | 1.2% |

### Russia（成功站 9982）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS57724 | DDOS-GUARD LTD | RU | 852 | 8.5% | 0.1% |
| 2 | AS9123 | JSC "TIMEWEB" | RU | 618 | 6.2% | 12.3% |
| 3 | AS198610 | Beget LLC | RU | 595 | 6.0% | 0.0% |
| 4 | AS197695 | "Domain names registrar REG.RU", Ltd | RU | 577 | 5.8% | 15.4% |
| 5 | AS29182 | JSC IOT | RU | 491 | 4.9% | 1.2% |
| 6 | AS51115 | HLL LLC | RU | 478 | 4.8% | 0.6% |
| 7 | AS50340 | JSC Selectel | RU | 465 | 4.7% | 3.4% |
| 8 | AS200350 | Yandex.Cloud LLC | RU | 426 | 4.3% | 0.9% |
| 9 | AS49505 | JSC Selectel | RU | 409 | 4.1% | 1.2% |
| 10 | AS13335 | Cloudflare | US | 353 | 3.5% | 85.6% |
| 11 | AS43298 | Storm Networks LLC | RU | 227 | 2.3% | 0.4% |
| 12 | AS201706 | SERVICEPIPE LLC | RU | 177 | 1.8% | 0.0% |

## 4. 依赖侧：无 AAAA 的第三方主机按 origin ASN 汇总（前 12）

「涉及站」= 至少加载了一个该 ASN 上无 AAAA 第三方主机的成功站（粗口径，不套 classify 的功能性规则，含 IPv4-only 站）；「其中 partial 站」= 这些站里首页有 AAAA 但被拖成 partial 的（该 ASN 是其阻塞者之一）。

### Japan（成功站 9914，partial 1153）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 3295 | 5249 | 809 | 70.2% |
| 2 | AS15169 | Google | US | 270 | 4708 | 700 | 60.7% |
| 3 | AS13335 | Cloudflare | US | 219 | 3496 | 593 | 51.4% |
| 4 | AS54113 | Fastly | US | 316 | 3535 | 537 | 46.6% |
| 5 | AS8075 | Microsoft | US | 137 | 3332 | 504 | 43.7% |
| 6 | AS396982 | Google | US | 484 | 2773 | 451 | 39.1% |
| 7 | AS24572 | Yahoo Japan | JP | 21 | 3040 | 426 | 36.9% |
| 8 | AS23816 | LY Corporation | JP | 26 | 2878 | 412 | 35.7% |
| 9 | AS16625 | Akamai | US | 122 | 2767 | 390 | 33.8% |
| 10 | AS20940 | Akamai | NL | 213 | 2158 | 321 | 27.8% |
| 11 | AS38631 | LY Corporation | JP | 39 | 1654 | 225 | 19.5% |
| 12 | AS2514 | NTT PC Communications, Inc. | JP | 26 | 1501 | 212 | 18.4% |

### China（成功站 9014，partial 1545）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS9808 | China Mobile Communications Group Co., Ltd. | CN | 137 | 2765 | 490 | 31.7% |
| 2 | AS13335 | Cloudflare | US | 181 | 475 | 268 | 17.3% |
| 3 | AS139341 | ACE | SG | 397 | 922 | 210 | 13.6% |
| 4 | AS37963 | Alibaba | CN | 997 | 1046 | 202 | 13.1% |
| 5 | AS16509 | Amazon | US | 713 | 457 | 154 | 10.0% |
| 6 | AS4837 | CHINA UNICOM China169 Backbone | CN | 408 | 1124 | 153 | 9.9% |
| 7 | AS15169 | Google | US | 90 | 434 | 139 | 9.0% |
| 8 | AS45090 | Tencent | CN | 247 | 421 | 129 | 8.3% |
| 9 | AS24429 | Alibaba | CN | 451 | 751 | 125 | 8.1% |
| 10 | AS8075 | Microsoft | US | 68 | 294 | 106 | 6.9% |
| 11 | AS54113 | Fastly | US | 104 | 210 | 87 | 5.6% |
| 12 | AS63199 | CDS Global Cloud Co., Ltd | US | 42 | 574 | 83 | 5.4% |

### Korea（成功站 9920，partial 972）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 222 | 1482 | 446 | 45.9% |
| 2 | AS16509 | Amazon | US | 1700 | 3434 | 400 | 41.2% |
| 3 | AS15169 | Google | US | 102 | 2798 | 287 | 29.5% |
| 4 | AS20940 | Akamai | NL | 168 | 3558 | 202 | 20.8% |
| 5 | AS8075 | Microsoft | US | 72 | 994 | 191 | 19.7% |
| 6 | AS16276 | OVH SAS | FR | 32 | 287 | 175 | 18.0% |
| 7 | AS23576 | NAVER Cloud Corp. | KR | 79 | 3338 | 149 | 15.3% |
| 8 | AS14618 | Amazon | US | 83 | 350 | 145 | 14.9% |
| 9 | AS54113 | Fastly | US | 101 | 713 | 129 | 13.3% |
| 10 | AS396982 | Google | US | 198 | 997 | 111 | 11.4% |
| 11 | AS24940 | Hetzner Online GmbH | DE | 24 | 130 | 85 | 8.7% |
| 12 | AS18160 | Kakao Corp | KR | 29 | 2506 | 82 | 8.4% |

### USA（成功站 9985，partial 2760）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 3883 | 4882 | 1861 | 67.4% |
| 2 | AS13335 | Cloudflare | US | 790 | 3808 | 1627 | 58.9% |
| 3 | AS15169 | Google | US | 634 | 3721 | 1444 | 52.3% |
| 4 | AS396982 | Google | US | 930 | 3010 | 1093 | 39.6% |
| 5 | AS54113 | Fastly | US | 423 | 2524 | 1027 | 37.2% |
| 6 | AS14618 | Amazon | US | 1346 | 2692 | 1013 | 36.7% |
| 7 | AS8075 | Microsoft | US | 470 | 2401 | 912 | 33.0% |
| 8 | AS20940 | Akamai | NL | 153 | 1494 | 545 | 19.7% |
| 9 | AS26667 | Magnite, Inc. | US | 6 | 1086 | 376 | 13.6% |
| 10 | AS62713 | PubMatic, Inc. | US | 10 | 992 | 337 | 12.2% |
| 11 | AS16625 | Akamai | US | 142 | 847 | 286 | 10.4% |
| 12 | AS16276 | OVH SAS | FR | 66 | 546 | 183 | 6.6% |

### Germany（成功站 10004，partial 2891）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 2181 | 3560 | 1501 | 51.9% |
| 2 | AS13335 | Cloudflare | US | 323 | 1711 | 934 | 32.3% |
| 3 | AS396982 | Google | US | 566 | 1989 | 822 | 28.4% |
| 4 | AS54113 | Fastly | US | 236 | 1835 | 809 | 28.0% |
| 5 | AS15169 | Google | US | 122 | 1751 | 749 | 25.9% |
| 6 | AS8075 | Microsoft | US | 236 | 1292 | 561 | 19.4% |
| 7 | AS24940 | Hetzner Online GmbH | DE | 831 | 1424 | 491 | 17.0% |
| 8 | AS14618 | Amazon | US | 220 | 653 | 290 | 10.0% |
| 9 | AS20940 | Akamai | NL | 128 | 784 | 276 | 9.5% |
| 10 | AS202053 | UpCloud Ltd | FI | 11 | 614 | 264 | 9.1% |
| 11 | AS16276 | OVH SAS | FR | 197 | 561 | 247 | 8.5% |
| 12 | AS16625 | Akamai | US | 85 | 459 | 182 | 6.3% |

### India（成功站 9957，partial 2131）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 1942 | 2740 | 1142 | 53.6% |
| 2 | AS15169 | Google | US | 167 | 2494 | 1032 | 48.4% |
| 3 | AS13335 | Cloudflare | US | 283 | 1654 | 762 | 35.8% |
| 4 | AS8075 | Microsoft | US | 196 | 1615 | 619 | 29.0% |
| 5 | AS396982 | Google | US | 416 | 1198 | 505 | 23.7% |
| 6 | AS54113 | Fastly | US | 148 | 818 | 339 | 15.9% |
| 7 | AS14618 | Amazon | US | 227 | 633 | 283 | 13.3% |
| 8 | AS2635 | Automattic, Inc | US | 31 | 338 | 179 | 8.4% |
| 9 | AS16276 | OVH SAS | FR | 90 | 308 | 161 | 7.6% |
| 10 | AS20940 | Akamai | NL | 71 | 472 | 152 | 7.1% |
| 11 | AS14061 | DigitalOcean, LLC | US | 160 | 233 | 103 | 4.8% |
| 12 | AS24940 | Hetzner Online GmbH | DE | 100 | 166 | 95 | 4.5% |

### France（成功站 9998，partial 2727）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 2374 | 3753 | 1449 | 53.1% |
| 2 | AS13335 | Cloudflare | US | 321 | 2084 | 1114 | 40.9% |
| 3 | AS15169 | Google | US | 131 | 2220 | 913 | 33.5% |
| 4 | AS54113 | Fastly | US | 237 | 1889 | 838 | 30.7% |
| 5 | AS396982 | Google | US | 584 | 1799 | 769 | 28.2% |
| 6 | AS8075 | Microsoft | US | 199 | 1621 | 676 | 24.8% |
| 7 | AS16276 | OVH SAS | FR | 889 | 1757 | 553 | 20.3% |
| 8 | AS14618 | Amazon | US | 243 | 722 | 356 | 13.1% |
| 9 | AS20940 | Akamai | NL | 108 | 784 | 341 | 12.5% |
| 10 | AS59253 | LEASEWEB SINGAPORE PTE. LTD. | SG | 23 | 445 | 202 | 7.4% |
| 11 | AS62713 | PubMatic, Inc. | US | 12 | 440 | 195 | 7.2% |
| 12 | AS16625 | Akamai | US | 92 | 403 | 187 | 6.9% |

### Italy（成功站 9990，partial 2420）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 2137 | 3680 | 1221 | 50.5% |
| 2 | AS13335 | Cloudflare | US | 277 | 2085 | 988 | 40.8% |
| 3 | AS15169 | Google | US | 101 | 2103 | 795 | 32.9% |
| 4 | AS54113 | Fastly | US | 260 | 1693 | 644 | 26.6% |
| 5 | AS396982 | Google | US | 499 | 1651 | 631 | 26.1% |
| 6 | AS8075 | Microsoft | US | 205 | 1263 | 465 | 19.2% |
| 7 | AS20940 | Akamai | NL | 142 | 961 | 393 | 16.2% |
| 8 | AS14618 | Amazon | US | 220 | 755 | 326 | 13.5% |
| 9 | AS16276 | OVH SAS | FR | 433 | 865 | 281 | 11.6% |
| 10 | AS24940 | Hetzner Online GmbH | DE | 332 | 588 | 237 | 9.8% |
| 11 | AS16625 | Akamai | US | 66 | 552 | 206 | 8.5% |
| 12 | AS14061 | DigitalOcean, LLC | US | 127 | 384 | 140 | 5.8% |

### UK（成功站 10003，partial 3569）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 3388 | 4719 | 2084 | 58.4% |
| 2 | AS13335 | Cloudflare | US | 481 | 3288 | 1813 | 50.8% |
| 3 | AS15169 | Google | US | 195 | 2800 | 1262 | 35.4% |
| 4 | AS54113 | Fastly | US | 329 | 2508 | 1134 | 31.8% |
| 5 | AS396982 | Google | US | 645 | 2370 | 1084 | 30.4% |
| 6 | AS8075 | Microsoft | US | 494 | 2363 | 1054 | 29.5% |
| 7 | AS20940 | Akamai | NL | 116 | 1352 | 581 | 16.3% |
| 8 | AS14618 | Amazon | US | 440 | 1285 | 579 | 16.2% |
| 9 | AS16625 | Akamai | US | 123 | 708 | 299 | 8.4% |
| 10 | AS14061 | DigitalOcean, LLC | US | 181 | 623 | 284 | 8.0% |
| 11 | AS16276 | OVH SAS | FR | 121 | 530 | 231 | 6.5% |
| 12 | AS24940 | Hetzner Online GmbH | DE | 104 | 378 | 164 | 4.6% |

### Russia（成功站 9982，partial 425）

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 涉及站 | 其中 partial 站 | 占全国 partial |
|---:|---|---|---|---:|---:|---:|---:|
| 1 | AS47764 | LLC VK | RU | 494 | 3390 | 147 | 34.6% |
| 2 | AS47541 | LLC VK | RU | 207 | 2056 | 91 | 21.4% |
| 3 | AS13335 | Cloudflare | US | 118 | 521 | 88 | 20.7% |
| 4 | AS39134 | EDINAYA SET LIMITED LIABILITY COMPANY | RU | 36 | 1694 | 86 | 20.2% |
| 5 | AS49505 | JSC Selectel | RU | 457 | 1698 | 57 | 13.4% |
| 6 | AS16509 | Amazon | US | 322 | 866 | 55 | 12.9% |
| 7 | AS50340 | JSC Selectel | RU | 319 | 1536 | 54 | 12.7% |
| 8 | AS200350 | Yandex.Cloud LLC | RU | 384 | 1531 | 46 | 10.8% |
| 9 | AS15169 | Google | US | 34 | 922 | 45 | 10.6% |
| 10 | AS63023 | GTHost | US | 154 | 1100 | 41 | 9.6% |
| 11 | AS7979 | Servers.com, Inc. | US | 47 | 856 | 40 | 9.4% |
| 12 | AS51115 | HLL LLC | RU | 838 | 1204 | 40 | 9.4% |

图：`figures/asn_providers_2026-09-02_jp-conoha_sites_10x10000_cnfixed.pdf|png`（(a) 各国 AAAA 首页按提供者类型构成；(b) 本土 AS vs 外来 AS 上的站的 AAAA 率）。

