# 谁在提供各国的 IPv6：origin ASN 视角（2026-08-27_jp-conoha_sites_pilot_200）

> `code/analysis/asn_report.py`；IP→ASN = RouteViews RIB ipasn46_20260904.dat（最长前缀匹配 origin AS），AS 名称/注册国 = asnames.json。每站取首页主机第一个 A / AAAA。分母 = 成功站（含 www 回退）。

「本土」= AS 注册国 = 站点所属国；Cloudflare 单列；「其他全球 CDN·云」= Google / Amazon / Akamai / Fastly / Microsoft / Alibaba / Tencent；其余外来 AS 归「其他外来」。HHI = AAAA 站 origin ASN 的赫芬达尔指数（×10000，越大越集中）。

## 1. 各国 AAAA 首页落在谁的 AS 上

| 国家 | 成功站 | AAAA 站 | 本土 AS | Cloudflare | 其他全球 CDN·云 | 其他外来 | HHI | IPv4-only 站本土 AS 占比 | 本土 AS 上的站 AAAA 率 | 外来 AS 上的站 AAAA 率 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Japan | 16 | 0 |  |  |  |  |  | 25.0 | 0.0 | 0.0 |
| China | 18 | 3 | 33.3 | 0.0 | 66.7 | 0.0 | 5556 | 66.7 | 9.1 | 28.6 |
| Korea | 19 | 2 | 0.0 | 100.0 | 0.0 | 0.0 | 10000 | 82.4 | 0.0 | 40.0 |
| USA | 20 | 11 | 36.4 | 0.0 | 63.6 | 0.0 | 1240 | 44.4 | 50.0 | 58.3 |
| Germany | 20 | 6 | 0.0 | 16.7 | 83.3 | 0.0 | 3889 | 42.9 | 0.0 | 42.9 |
| India | 12 | 1 | 100.0 | 0.0 | 0.0 | 0.0 | 10000 | 63.6 | 12.5 | 0.0 |
| France | 16 | 3 | 33.3 | 0.0 | 66.7 | 0.0 | 3333 | 53.8 | 12.5 | 25.0 |
| Italy | 19 | 2 | 0.0 | 50.0 | 50.0 | 0.0 | 5000 | 23.5 | 0.0 | 13.3 |
| UK | 20 | 4 | 0.0 | 25.0 | 75.0 | 0.0 | 3750 | 6.2 | 0.0 | 21.1 |
| Russia | 19 | 4 | 100.0 | 0.0 | 0.0 | 0.0 | 3750 | 100.0 | 21.1 |  |
| ALL | 179 | 36 | 30.6 | 13.9 | 55.6 | 0.0 | 1049 | 50.3 | 13.3 | 26.0 |

## 2. 各国 IPv6 提供者排名（AAAA 站的 origin ASN，前 5）

### Japan（AAAA 站 0）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|

### China（AAAA 站 3）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS37963 | Alibaba | CN | 2 | 66.7% | 66.7% |
| 2 | AS4811 | China Telecom (Group) | CN | 1 | 33.3% | 100.0% |

### Korea（AAAA 站 2）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 2 | 100.0% | 100.0% |

### USA（AAAA 站 11）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS15169 | Google | US | 2 | 18.2% | 18.2% |
| 2 | AS20940 | Akamai | NL | 2 | 18.2% | 36.4% |
| 3 | AS32934 | Facebook, Inc. | US | 1 | 9.1% | 45.5% |
| 4 | AS714 | Apple Inc. | US | 1 | 9.1% | 54.5% |
| 5 | AS14907 | Wikimedia Foundation Inc. | US | 1 | 9.1% | 63.6% |

### Germany（AAAA 站 6）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 3 | 50.0% | 50.0% |
| 2 | AS20940 | Akamai | NL | 2 | 33.3% | 83.3% |
| 3 | AS13335 | Cloudflare | US | 1 | 16.7% | 100.0% |

### India（AAAA 站 1）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS137661 | Rajcomp Info Services Ltd. | IN | 1 | 100.0% | 100.0% |

### France（AAAA 站 3）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS20940 | Akamai | NL | 1 | 33.3% | 33.3% |
| 2 | AS16509 | Amazon | US | 1 | 33.3% | 66.7% |
| 3 | AS12322 | Free SAS | FR | 1 | 33.3% | 100.0% |

### Italy（AAAA 站 2）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS13335 | Cloudflare | US | 1 | 50.0% | 50.0% |
| 2 | AS16509 | Amazon | US | 1 | 50.0% | 100.0% |

### UK（AAAA 站 4）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS20940 | Akamai | NL | 2 | 50.0% | 50.0% |
| 2 | AS13335 | Cloudflare | US | 1 | 25.0% | 75.0% |
| 3 | AS54113 | Fastly | US | 1 | 25.0% | 100.0% |

### Russia（AAAA 站 4）

| # | ASN | 组织 | AS 国 | 站数 | 份额 | 累计 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS47764 | LLC VK | RU | 2 | 50.0% | 50.0% |
| 2 | AS57073 | LLC Wildberries | RU | 1 | 25.0% | 75.0% |
| 3 | AS13238 | YANDEX LLC | RU | 1 | 25.0% | 100.0% |

## 3. 各国最大托管商（按首页 IPv4 origin ASN）与其 IPv6 开通率（前 5）

回答「哪些托管了很多站的商家没开 IPv6」。AAAA 率 = 该 ASN 上的站里首页有 AAAA 的比例（AAAA 可能由另一 AS 提供，如 CF 前置）。

### Japan（成功站 16）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 9 | 56.2% | 0.0% |
| 2 | AS16625 | Akamai | US | 2 | 12.5% | 0.0% |
| 3 | AS23816 | LY Corporation | JP | 1 | 6.2% | 0.0% |
| 4 | AS23820 | Rakuten Group, Inc. | JP | 1 | 6.2% | 0.0% |
| 5 | AS54113 | Fastly | US | 1 | 6.2% | 0.0% |

### China（成功站 18）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS137718 | Beijing Volcano Engine Technology Co., Ltd. | CN | 2 | 11.1% | 0.0% |
| 2 | AS23724 | IDC, China Telecommunications Corporation | CN | 2 | 11.1% | 0.0% |
| 3 | AS132203 | Tencent | CN | 2 | 11.1% | 0.0% |
| 4 | AS37963 | Alibaba | CN | 2 | 11.1% | 100.0% |
| 5 | AS55990 | Huawei Cloud Service data center | CN | 1 | 5.6% | 0.0% |

### Korea（成功站 19）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS3786 | LG DACOM Corporation | KR | 3 | 15.8% | 0.0% |
| 2 | AS4766 | Korea Telecom | KR | 3 | 15.8% | 0.0% |
| 3 | AS16509 | Amazon | US | 2 | 10.5% | 0.0% |
| 4 | AS13335 | Cloudflare | US | 2 | 10.5% | 100.0% |
| 5 | AS9318 | SK Broadband Co Ltd | KR | 2 | 10.5% | 0.0% |

### USA（成功站 20）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS15169 | Google | US | 2 | 10.0% | 100.0% |
| 2 | AS20940 | Akamai | NL | 2 | 10.0% | 50.0% |
| 3 | AS54113 | Fastly | US | 2 | 10.0% | 50.0% |
| 4 | AS16625 | Akamai | US | 2 | 10.0% | 50.0% |
| 5 | AS32934 | Facebook, Inc. | US | 1 | 5.0% | 100.0% |

### Germany（成功站 20）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 8 | 40.0% | 37.5% |
| 2 | AS20940 | Akamai | NL | 3 | 15.0% | 33.3% |
| 3 | AS12337 | noris network AG | DE | 1 | 5.0% | 0.0% |
| 4 | AS15456 | InterNetX GmbH | DE | 1 | 5.0% | 0.0% |
| 5 | AS5539 | SpaceNet AG | DE | 1 | 5.0% | 0.0% |

### India（成功站 12）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 2 | 16.7% | 0.0% |
| 2 | ASNone | (unrouted) |  | 1 | 8.3% | 0.0% |
| 3 | AS45644 | IT-Networking Department | IN | 1 | 8.3% | 0.0% |
| 4 | AS133231 | Goods And Services Tax Network | IN | 1 | 8.3% | 0.0% |
| 5 | AS137661 | Rajcomp Info Services Ltd. | IN | 1 | 8.3% | 100.0% |

### France（成功站 16）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 5 | 31.2% | 20.0% |
| 2 | AS20940 | Akamai | NL | 2 | 12.5% | 50.0% |
| 3 | AS13335 | Cloudflare | US | 1 | 6.2% | 0.0% |
| 4 | AS35676 | La Poste S.A. | FR | 1 | 6.2% | 0.0% |
| 5 | AS34177 | Celeste SAS | FR | 1 | 6.2% | 0.0% |

### Italy（成功站 19）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 5 | 26.3% | 20.0% |
| 2 | AS20940 | Akamai | NL | 4 | 21.1% | 0.0% |
| 3 | AS8075 | Microsoft | US | 2 | 10.5% | 0.0% |
| 4 | AS13335 | Cloudflare | US | 1 | 5.3% | 100.0% |
| 5 | AS54113 | Fastly | US | 1 | 5.3% | 0.0% |

### UK（成功站 20）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 7 | 35.0% | 0.0% |
| 2 | AS20940 | Akamai | NL | 2 | 10.0% | 50.0% |
| 3 | AS16625 | Akamai | US | 2 | 10.0% | 50.0% |
| 4 | AS13335 | Cloudflare | US | 2 | 10.0% | 50.0% |
| 5 | AS54113 | Fastly | US | 2 | 10.0% | 50.0% |

### Russia（成功站 19）

| # | ASN | 组织 | AS 国 | 站数 | 占全国 | 其中有 AAAA |
|---:|---|---|---|---:|---:|---:|
| 1 | AS47541 | LLC VK | RU | 3 | 15.8% | 0.0% |
| 2 | AS47764 | LLC VK | RU | 3 | 15.8% | 66.7% |
| 3 | AS51115 | HLL LLC | RU | 2 | 10.5% | 0.0% |
| 4 | AS44386 | LLC Internet Solutions | RU | 1 | 5.3% | 0.0% |
| 5 | AS12389 | PJSC Rostelecom | RU | 1 | 5.3% | 0.0% |

## 4. 依赖侧：无 AAAA 的第三方主机按 origin ASN 汇总（拖住的站数，前 5）

### Japan

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS15169 | Google | US | 11 | 9 | 56.2% |
| 2 | AS16509 | Amazon | US | 56 | 9 | 56.2% |
| 3 | AS24572 | Yahoo Japan | JP | 5 | 8 | 50.0% |
| 4 | AS8075 | Microsoft | US | 8 | 7 | 43.8% |
| 5 | AS54113 | Fastly | US | 15 | 7 | 43.8% |

### China

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS24429 | Alibaba | CN | 15 | 7 | 38.9% |
| 2 | AS54994 | Meteverse Limited. | CA | 8 | 3 | 16.7% |
| 3 | AS20940 | Akamai | NL | 11 | 3 | 16.7% |
| 4 | AS45102 | Alibaba | CN | 10 | 3 | 16.7% |
| 5 | AS8075 | Microsoft | US | 4 | 2 | 11.1% |

### Korea

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS20940 | Akamai | NL | 15 | 6 | 31.6% |
| 2 | AS15169 | Google | US | 3 | 6 | 31.6% |
| 3 | AS23576 | NAVER Cloud Corp. | KR | 5 | 5 | 26.3% |
| 4 | AS16625 | Akamai | US | 5 | 4 | 21.1% |
| 5 | AS16509 | Amazon | US | 15 | 4 | 21.1% |

### USA

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS54113 | Fastly | US | 18 | 7 | 35.0% |
| 2 | AS16509 | Amazon | US | 55 | 7 | 35.0% |
| 3 | AS396982 | Google | US | 31 | 7 | 35.0% |
| 4 | AS8075 | Microsoft | US | 9 | 5 | 25.0% |
| 5 | AS15169 | Google | US | 9 | 5 | 25.0% |

### Germany

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 15 | 8 | 40.0% |
| 2 | AS20940 | Akamai | NL | 3 | 2 | 10.0% |
| 3 | AS16625 | Akamai | US | 4 | 2 | 10.0% |
| 4 | AS8560 | IONOS SE | DE | 4 | 1 | 5.0% |
| 5 | AS396982 | Google | US | 1 | 1 | 5.0% |

### India

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 14 | 3 | 25.0% |
| 2 | AS13335 | Cloudflare | US | 2 | 2 | 16.7% |
| 3 | AS140641 | YOTTA NETWORK SERVICES PRIVATE LIMITED | IN | 1 | 1 | 8.3% |
| 4 | AS54113 | Fastly | US | 1 | 1 | 8.3% |
| 5 | AS16625 | Akamai | US | 2 | 1 | 8.3% |

### France

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 59 | 8 | 50.0% |
| 2 | AS396982 | Google | US | 27 | 6 | 37.5% |
| 3 | AS16276 | OVH SAS | FR | 15 | 5 | 31.2% |
| 4 | AS54113 | Fastly | US | 13 | 4 | 25.0% |
| 5 | AS20940 | Akamai | NL | 13 | 3 | 18.8% |

### Italy

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 28 | 13 | 68.4% |
| 2 | AS20940 | Akamai | NL | 6 | 5 | 26.3% |
| 3 | AS396982 | Google | US | 5 | 4 | 21.1% |
| 4 | AS16276 | OVH SAS | FR | 2 | 2 | 10.5% |
| 5 | AS54113 | Fastly | US | 2 | 2 | 10.5% |

### UK

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS16509 | Amazon | US | 8 | 5 | 25.0% |
| 2 | AS396982 | Google | US | 10 | 4 | 20.0% |
| 3 | AS13335 | Cloudflare | US | 5 | 3 | 15.0% |
| 4 | AS20940 | Akamai | NL | 6 | 2 | 10.0% |
| 5 | AS54113 | Fastly | US | 3 | 2 | 10.0% |

### Russia

| # | ASN | 组织 | AS 国 | 无 AAAA 主机数 | 被拖住的站 | 占全国成功站 |
|---:|---|---|---|---:|---:|---:|
| 1 | AS47764 | LLC VK | RU | 22 | 13 | 68.4% |
| 2 | AS47541 | LLC VK | RU | 54 | 7 | 36.8% |
| 3 | AS39134 | EDINAYA SET LIMITED LIABILITY COMPANY | RU | 2 | 6 | 31.6% |
| 4 | AS200350 | Yandex.Cloud LLC | RU | 11 | 5 | 26.3% |
| 5 | AS15169 | Google | US | 6 | 5 | 26.3% |

