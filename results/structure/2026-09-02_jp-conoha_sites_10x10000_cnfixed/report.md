# 结构分析报告 — 2026-09-02_jp-conoha_sites_10x10000_cnfixed

一国的 IPv6 采用率由什么构成：托管方式、依赖结构、组织类型、第三方生态，以及「补上哪些主机最划算」的反事实。只用本轮测量输出；/32 前缀归属经 RDAP 核对（`PREFIX_OWNERS`）。分母 = 成功站，依赖规则同 classify.py。

## 1. Cloudflare 前置 × IPv6（按首页 A 记录是否落在 Cloudflare 网段）

CF 默认开启 IPv6 → 「CF 站无 AAAA」= 站长主动关闭（CF 面板 IPv6 Compatibility 开关），是能测出的唯一「主动抵触」指标。

| 国家 | 成功站 | CF 前置 | CF 站 AAAA | **CF 站主动关闭 IPv6** | CF 站 full | 非 CF 站 AAAA | 非 CF 站 full | 全国 AAAA 站中非 CF 占比 |
|---|---|---|---|---|---|---|---|---|
| Japan | 9,914 | 8.7% | 79.8% | **20.2%** | 20.1% | 8.8% | 1.8% | 53.7% |
| China | 9,014 | 11.5% | 90.6% | **9.4%** | 36.4% | 26.3% | 14.0% | 69.0% |
| Korea | 9,920 | 19.2% | 87.9% | **12.1%** | 43.8% | 3.0% | 1.3% | 12.7% |
| USA | 9,985 | 26.8% | 81.9% | **18.1%** | 26.6% | 22.1% | 4.6% | 42.5% |
| Germany | 10,004 | 20.1% | 88.5% | **11.5%** | 24.3% | 28.0% | 8.0% | 55.8% |
| India | 9,957 | 25.6% | 92.6% | **7.4%** | 47.1% | 22.5% | 9.4% | 41.4% |
| France | 9,998 | 26.0% | 88.9% | **11.1%** | 26.9% | 20.5% | 5.4% | 39.6% |
| Italy | 9,990 | 21.8% | 90.0% | **10.0%** | 25.5% | 17.8% | 4.8% | 41.6% |
| UK | 10,003 | 33.2% | 88.4% | **11.6%** | 18.8% | 23.1% | 4.3% | 34.5% |
| Russia | 9,982 | 3.2% | 94.1% | **5.9%** | 40.6% | 3.9% | 1.3% | 55.9% |

## 2. 有 AAAA 的首页落在哪些 IPv6 /32（谁在提供这个国家的 IPv6）

| 国家 | AAAA 站 | top-5 覆盖 | top-5 前缀（占该国 AAAA 站比） |
|---|---|---|---|
| Japan | 1,489 | 84.8% | 2606:4700::/32 Cloudflare 46.1%; 2600:9000::/32 Amazon CloudFront 25.0%; 2620:127::/32 Shopify 6.1%; 2600:140b::/32 Akamai 5.9%; 2a04:4e42::/32 Fastly 1.7% |
| China | 3,036 | 44.2% | 2606:4700::/32 Cloudflare 30.8%; 2001:250::/32 CERNET (CN) 4.9%; 2001:da8::/32 CERNET2 (CN) 4.3%; 2600:140b::/32 Akamai 2.3%; 2409:8c6a::/32 China Mobile 1.9% |
| Korea | 1,913 | 96.0% | 2606:4700::/32 Cloudflare 87.2%; 2600:9000::/32 Amazon CloudFront 5.0%; 2600:140b::/32 Akamai 1.6%; 2400:52e0::/32 Bunny CDN 1.3%; 2001:67c::/32 0.9% |
| USA | 3,810 | 81.1% | 2606:4700::/32 Cloudflare 56.1%; 2620:127::/32 Shopify 7.7%; 2600:9000::/32 Amazon CloudFront 6.7%; 2600:140b::/32 Akamai 6.4%; 2620:cb::/32 Webflow 4.3% |
| Germany | 4,019 | 72.0% | 2606:4700::/32 Cloudflare 43.0%; 2a01:4f8::/32 Hetzner (DE) 10.3%; 2620:127::/32 Shopify 8.6%; 2600:9000::/32 Amazon CloudFront 5.8%; 2600:140b::/32 Akamai 4.2% |
| India | 4,029 | 92.1% | 2606:4700::/32 Cloudflare 58.5%; 2600:9000::/32 Amazon CloudFront 13.7%; 2a02:4780::/32 Hostinger 9.6%; 2620:127::/32 Shopify 6.4%; 2600:140b::/32 Akamai 3.9% |
| France | 3,826 | 82.7% | 2606:4700::/32 Cloudflare 58.7%; 2620:127::/32 Shopify 9.0%; 2001:41d0::/32 OVH (FR) 7.8%; 2600:140b::/32 Akamai 3.8%; 2600:9000::/32 Amazon CloudFront 3.5% |
| Italy | 3,351 | 85.9% | 2606:4700::/32 Cloudflare 57.5%; 2620:127::/32 Shopify 11.0%; 2a00:6d40::/32 Aruba (IT) 8.5%; 2600:9000::/32 Amazon CloudFront 5.5%; 2600:140b::/32 Akamai 3.4% |
| UK | 4,482 | 88.9% | 2606:4700::/32 Cloudflare 64.6%; 2620:127::/32 Shopify 11.5%; 2600:9000::/32 Amazon CloudFront 5.5%; 2603:1061::/32 Microsoft 4.1%; 2600:140b::/32 Akamai 3.1% |
| Russia | 682 | 73.6% | 2606:4700::/32 Cloudflare 44.1%; 2a00:f940::/32 Reg.ru (RU) 13.0%; 2a03:6f00::/32 Timeweb (RU) 10.4%; 2a00:15f8::/32 Masterhost (RU) 3.7%; 2a00:ab00::/32 Selectel (RU) 2.3% |

## 3. AAAA-but-unreachable 站的前缀聚类（不可达站 ≥ 20 的国家）

**China**（n=251）：2409:8c6a::/32 China Mobile 33/52 不可达; 2001:250::/32 CERNET (CN) 19/149 不可达; 2001:da8::/32 CERNET2 (CN) 14/130 不可达; 240e:604::/32 China Telecom 6/11 不可达; 240e:66b::/32 China Telecom 6/7 不可达; 240e:95e::/32 China Telecom 5/9 不可达

**Germany**（n=43）：2a01:4f8::/32 Hetzner (DE) 14/413 不可达; 2001:4c80::/32 3/4 不可达; 2001:638::/32 3/29 不可达; 2a01:238::/32 2/36 不可达; 2a05:d014::/32 2/33 不可达; 2a02:100e::/32 2/2 不可达

**India**（n=25）：2001:4408::/32 4/6 不可达; 2406:da1a::/32 4/42 不可达; 2400:3b00::/32 3/4 不可达; 2404:4100::/32 2/6 不可达; 2405:8a00::/32 1/1 不可达; 2404:a800::/32 1/1 不可达

**Italy**（n=21）：2a00:6d40::/32 Aruba (IT) 7/283 不可达; 2a01:4f8::/32 Hetzner (DE) 4/44 不可达; 2001:41d0::/32 OVH (FR) 2/66 不可达; 2a05:d018::/32 2/5 不可达; fe80::/32 1/1 不可达; ::/32 1/1 不可达

**Russia**（n=67）：2a03:6f00::/32 Timeweb (RU) 25/69 不可达; 2a00:f940::/32 Reg.ru (RU) 9/87 不可达; 2a03:6f01::/32 4/5 不可达; 2a00:ab00::/32 Selectel (RU) 3/16 不可达; 2a05:93c4::/32 3/3 不可达; 2a01:230::/32 2/7 不可达

## 4. 依赖数 × 分类：full 是不是小站现象

| 国家 | full 站依赖数中位数 | partial | ipv4_only |
|---|---|---|---|
| Japan | 5 | 27 | 19 |
| China | 1 | 7 | 4 |
| Korea | 3 | 12 | 12 |
| USA | 2 | 25 | 15 |
| Germany | 2 | 13 | 7 |
| India | 4 | 18 | 9 |
| France | 2 | 17 | 11 |
| Italy | 4 | 18 | 11 |
| UK | 2 | 19 | 13 |
| Russia | 2 | 13 | 10 |
| ALL | 2 | 17 | 11 |

| 依赖主机数 | 站数 | 首页 AAAA | full | partial |
|---|---|---|---|---|
| 1–1 | 14,248 | 24.6% | 24.6% | 0.0% |
| 2–5 | 20,383 | 41.5% | 19.1% | 22.3% |
| 6–10 | 15,881 | 26.8% | 10.5% | 16.4% |
| 11–20 | 21,013 | 27.2% | 4.3% | 22.8% |
| 21–50 | 20,626 | 32.0% | 0.3% | 31.7% |
| 51+ | 7,259 | 29.1% | 0.0% | 29.1% |

## 5. 首页 vs 首页+5内链：内链把多少 home-full 站拉成 partial

| 国家 | 仅首页 full | +内链 full | home-full 中被内链拉成 partial | 依赖数中位数 首页 / +内链 |
|---|---|---|---|---|
| Japan | 4.4% | 3.4% | 23.5% | 14 / 19 |
| China | 17.2% | 15.5% | 10.4% | 3 / 4 |
| Korea | 10.1% | 9.5% | 6.0% | 8 / 11 |
| USA | 11.9% | 10.5% | 11.8% | 11 / 15 |
| Germany | 13.5% | 11.3% | 16.3% | 6 / 7 |
| India | 20.8% | 19.1% | 8.3% | 7 / 9 |
| France | 13.1% | 11.0% | 15.8% | 9 / 11 |
| Italy | 11.1% | 9.3% | 16.1% | 10 / 12 |
| UK | 10.8% | 9.1% | 15.2% | 10 / 13 |
| Russia | 2.9% | 2.6% | 12.6% | 8 / 10 |

## 6. 结构化二级域 = 组织类型 × 三层口径（注册体系编码组织类型的五国）

| 国家 | 类型 | 站数 | AAAA | A-full | partial | C-full |
|---|---|---|---|---|---|---|
| Japan | flat(other) | 3,687 | 17.3% | 4.8% | 12.4% | 15.0% |
| Japan | flat(.jp) | 3,478 | 12.9% | 2.4% | 10.4% | 10.4% |
| Japan | company | 1,990 | 14.9% | 2.3% | 12.7% | 10.7% |
| Japan | academic | 307 | 12.7% | 3.3% | 9.4% | 9.1% |
| Japan | org | 211 | 7.6% | 1.4% | 6.2% | 6.6% |
| Japan | network | 109 | 13.8% | 0.9% | 12.8% | 8.3% |
| Japan | gov | 96 | 31.2% | 11.5% | 19.8% | 27.1% |
| Japan | school | 31 | 9.7% | 6.5% | 3.2% | 9.7% |
| Korea | flat(other) | 5,170 | 31.7% | 16.3% | 15.4% | 30.8% |
| Korea | company | 2,787 | 7.3% | 2.8% | 4.6% | 6.4% |
| Korea | flat(.kr) | 844 | 6.9% | 2.3% | 4.6% | 6.2% |
| Korea | org | 520 | 1.9% | 0.2% | 1.7% | 1.3% |
| Korea | gov | 414 | 0.5% | 0.5% | 0.0% | 0.5% |
| Korea | academic | 160 | 0.6% | 0.0% | 0.6% | 0.0% |
| China | flat(other) | 5,742 | 26.6% | 10.5% | 16.1% | 23.3% |
| China | flat(.cn) | 1,213 | 19.2% | 8.0% | 11.2% | 15.7% |
| China | gov | 1,038 | 67.4% | 41.8% | 25.6% | 66.6% |
| China | company | 895 | 26.1% | 12.4% | 13.7% | 22.7% |
| China | academic | 625 | 51.8% | 38.2% | 13.6% | 46.9% |
| China | org | 99 | 12.1% | 3.0% | 9.1% | 10.1% |
| China | network | 35 | 20.0% | 14.3% | 5.7% | 20.0% |
| UK | company | 5,150 | 48.4% | 9.2% | 39.2% | 44.3% |
| UK | flat(other) | 3,431 | 44.3% | 8.5% | 35.8% | 40.3% |
| UK | org | 448 | 45.1% | 12.9% | 32.1% | 41.3% |
| UK | gov | 444 | 23.2% | 10.1% | 13.1% | 20.5% |
| UK | academic | 224 | 29.9% | 6.2% | 23.7% | 25.9% |
| UK | public_service | 160 | 14.4% | 6.9% | 7.5% | 13.8% |
| UK | flat(.uk) | 143 | 49.7% | 12.6% | 37.1% | 43.4% |
| India | flat(other) | 5,852 | 45.8% | 22.7% | 23.1% | 43.5% |
| India | flat(.in) | 2,401 | 40.0% | 15.7% | 24.2% | 36.7% |
| India | academic | 733 | 25.9% | 11.9% | 14.1% | 22.5% |
| India | gov | 489 | 10.4% | 8.6% | 1.8% | 10.0% |
| India | company | 388 | 30.4% | 12.6% | 17.8% | 27.8% |
| India | org | 56 | 41.1% | 17.9% | 23.2% | 32.1% |

## 7. 软失败：成功站的主文档状态码与 http-only 入口

| 国家 | http-only 入口 | 2xx | 4xx | 5xx | 无状态码 |
|---|---|---|---|---|---|
| Japan | 1.5% | 86.7% | 9.3% | 0.5% | 3.5% |
| China | 8.1% | 61.0% | 16.9% | 2.6% | 19.4% |
| Korea | 2.5% | 82.6% | 11.5% | 0.8% | 5.1% |
| USA | 0.7% | 74.9% | 21.1% | 0.8% | 3.2% |
| Germany | 0.4% | 85.3% | 12.0% | 0.6% | 2.0% |
| India | 1.4% | 84.9% | 10.6% | 1.2% | 3.1% |
| France | 1.1% | 80.8% | 15.6% | 0.8% | 2.8% |
| Italy | 1.2% | 83.3% | 12.1% | 1.6% | 2.9% |
| UK | 0.6% | 75.3% | 20.1% | 0.6% | 3.9% |
| Russia | 1.1% | 85.2% | 9.0% | 1.2% | 4.6% |

## 8. 跨域重定向与 apex–落地主机 AAAA 不一致

| 国家 | 跨 eTLD+1 重定向 | 其 AAAA | 同域站 AAAA | 落地后缀 top-3 | apex 有 AAAA 落地无 | apex 无 AAAA 落地有 |
|---|---|---|---|---|---|---|
| Japan | 2.5% | 26.4% | 14.7% | co.jp 65, com 59, jp 56 | 0.2% | 5.9% |
| China | 2.8% | 42.6% | 31.1% | com 122, cn 23, cc 18 | 0.8% | 11.5% |
| Korea | 5.8% | 61.1% | 16.7% | com 335, co.kr 46, net 31 | 0.2% | 2.2% |
| USA | 5.5% | 35.4% | 38.3% | com 422, gov 44, org 28 | 0.7% | 13.0% |
| Germany | 2.7% | 41.5% | 40.1% | com 121, de 114, net 4 | 0.9% | 8.4% |
| India | 3.8% | 46.4% | 40.2% | com 187, in 48, ai 24 | 0.4% | 6.4% |
| France | 3.0% | 30.8% | 38.5% | com 136, fr 99, gouv.fr 9 | 1.1% | 8.2% |
| Italy | 2.5% | 31.2% | 33.6% | com 103, it 82, gov.it 11 | 0.6% | 7.0% |
| UK | 3.5% | 53.4% | 44.5% | com 185, co.uk 75, gov.uk 33 | 0.6% | 13.1% |
| Russia | 3.0% | 9.0% | 6.8% | ru 105, com 80, casino 10 | 0.6% | 0.3% |

## 9. 第三方生态：嵌入率 top-8 主机（✓ 有 AAAA / ✗ 无）、第三方 TLD 构成、集中度

- **Japan**：www.googletagmanager.com 78.2%✓; www.google.com 60.9%✓; www.google.co.jp 60.7%✓; stats.g.doubleclick.net 57.7%✓; analytics.google.com 57.2%✓; www.google-analytics.com 56.7%✓; fonts.gstatic.com 55.9%✓; fonts.googleapis.com 55.2%✓
- **China**：hm.baidu.com 26.9%✗; www.googletagmanager.com 12.8%✓; www.google-analytics.com 9.6%✓; static.cloudflareinsights.com 6.8%✓; www.google.com 6.1%✓; www.google.co.jp 5.8%✓; stats.g.doubleclick.net 5.4%✓; analytics.google.com 5.3%✓
- **Korea**：www.googletagmanager.com 53.6%✓; fonts.googleapis.com 43.6%✓; fonts.gstatic.com 40.2%✓; www.google.com 38.4%✓; www.google.co.jp 35.7%✓; googleads.g.doubleclick.net 33.2%✓; www.google-analytics.com 32.9%✓; cdn.jsdelivr.net 32.3%✓
- **USA**：www.googletagmanager.com 60.0%✓; fonts.gstatic.com 51.3%✓; www.google.com 49.0%✓; fonts.googleapis.com 47.8%✓; www.google.co.jp 40.0%✓; analytics.google.com 37.7%✓; stats.g.doubleclick.net 37.5%✓; googleads.g.doubleclick.net 35.0%✓
- **Germany**：www.googletagmanager.com 40.2%✓; www.google.com 25.5%✓; fonts.gstatic.com 21.6%✓; fonts.googleapis.com 17.2%✓; pagead2.googlesyndication.com 16.7%✓; www.google-analytics.com 16.6%✓; googleads.g.doubleclick.net 15.6%✓; www.google.co.jp 15.4%✓
- **India**：fonts.gstatic.com 53.9%✓; fonts.googleapis.com 53.0%✓; www.googletagmanager.com 48.3%✓; www.google.com 42.3%✓; googleads.g.doubleclick.net 32.4%✓; www.google-analytics.com 30.7%✓; www.google.co.jp 28.3%✓; analytics.google.com 26.7%✓
- **France**：www.googletagmanager.com 54.3%✓; fonts.gstatic.com 45.8%✓; fonts.googleapis.com 41.7%✓; www.google.com 37.6%✓; www.google-analytics.com 28.3%✓; googleads.g.doubleclick.net 24.3%✓; www.google.co.jp 23.2%✓; pagead2.googlesyndication.com 22.3%✓
- **Italy**：www.googletagmanager.com 58.3%✓; fonts.gstatic.com 54.1%✓; fonts.googleapis.com 50.2%✓; www.google.com 40.0%✓; www.google-analytics.com 36.7%✓; pagead2.googlesyndication.com 25.4%✓; connect.facebook.net 23.8%✓; googleads.g.doubleclick.net 23.2%✓
- **UK**：www.googletagmanager.com 60.0%✓; fonts.gstatic.com 45.5%✓; fonts.googleapis.com 41.5%✓; www.google.com 41.2%✓; www.google-analytics.com 35.6%✓; www.google.co.jp 27.5%✓; connect.facebook.net 26.1%✓; googleads.g.doubleclick.net 25.7%✓
- **Russia**：mc.yandex.ru 70.8%✓; hdrc.yandex.net 57.2%✓; yastatic.net 37.1%✓; fonts.gstatic.com 34.2%✓; fonts.googleapis.com 31.3%✓; privacy-cs.mail.ru 28.8%✓; top-fwz1.mail.ru 28.7%✗; www.googletagmanager.com 26.2%✓

| 国家 | 唯一第三方主机 | 主机×站对 | 覆盖 50% 所需主机 | 覆盖 80% | 第三方 TLD top-5 |
|---|---|---|---|---|---|
| Japan | 15,066 | 300,645 | 84 | 489 | com 0.541, net 0.190, jp 0.149, ms 0.034, io 0.025 |
| China | 12,210 | 49,549 | 203 | 2915 | com 0.694, cn 0.101, net 0.092, jp 0.016, ms 0.015 |
| Korea | 10,954 | 169,601 | 44 | 318 | com 0.581, net 0.232, kr 0.043, io 0.042, jp 0.023 |
| USA | 19,616 | 241,365 | 122 | 900 | com 0.675, net 0.174, io 0.031, ms 0.024, org 0.020 |
| Germany | 15,162 | 143,760 | 175 | 1009 | com 0.625, net 0.149, io 0.041, de 0.040, eu 0.030 |
| India | 11,380 | 129,711 | 35 | 503 | com 0.652, net 0.160, ms 0.044, jp 0.024, io 0.023 |
| France | 14,536 | 166,869 | 111 | 771 | com 0.648, net 0.147, io 0.065, ms 0.023, org 0.016 |
| Italy | 14,534 | 167,655 | 94 | 753 | com 0.697, net 0.138, io 0.031, it 0.022, ms 0.019 |
| UK | 17,040 | 228,289 | 161 | 784 | com 0.689, net 0.147, io 0.040, ms 0.028, jp 0.015 |
| Russia | 11,552 | 158,923 | 88 | 557 | ru 0.356, com 0.353, net 0.161, io 0.038, ai 0.015 |

## 10. 反事实：若这些主机补上 AAAA，多少 partial 站升为 full（贪心，累计）

阻塞者 = partial 站依赖集合里无 AAAA 的主机（含第一方子域）。每步「修复」一个主机，统计阻塞集合清空（升 full）的站数；贪心取立刻升 full 最多者，并列看拖累数。

partial 站的阻塞者个数分布：1 个 30.4%、2 个 10.8%、3–5 个 18.5%、≥6 个 40.3%（中位数 4）。

**全体**（成功站 99,448，现 full 10.1%；贪心 = 每步修「立刻让最多站升 full」的主机）：

| 修复主机数 k | 第 k 个主机 | 其拖累站数 | 累计升 full | full 率变为 |
|---|---|---|---|---|
| 1 | hagen.challenges.cloudflare.com | 3,669 | 3,299 | 13.4% |
| 2 | ad.doubleclick.net | 5,739 | 3,535 | 13.7% |
| 3 | s.w.org | 528 | 3,681 | 13.8% |
| 4 | hm.baidu.com | 450 | 3,797 | 13.9% |
| 5 | odd.o99hub.com | 87 | 3,875 | 14.0% |
| 10 | i.imgur.com | 103 | 4,168 | 14.3% |
| 20 | static.klaviyo.com | 1,610 | 4,485 | 14.6% |
| 50 | d.delivery.consentmanager.net | 81 | 5,082 | 15.2% |
| 100 | clickiocmp.com | 98 | 5,731 | 15.9% |

各国修复 top-10 主机后（同一贪心）：

| 国家 | 现 full | 修 1 个后 | 修 5 个后 | 修 10 个后 | 前 3 个主机 |
|---|---|---|---|---|---|
| Japan | 3.4% | 4.1% | 4.5% | 4.7% | hagen.challenges.cloudflare.com, ad.doubleclick.net, s.w.org |
| China | 15.5% | 17.0% | 19.1% | 19.7% | hagen.challenges.cloudflare.com, hm.baidu.com, ta.trs.cn |
| Korea | 9.5% | 12.0% | 12.3% | 12.6% | hagen.challenges.cloudflare.com, s.w.org, i.imgur.com |
| USA | 10.5% | 14.9% | 15.5% | 15.8% | hagen.challenges.cloudflare.com, ad.doubleclick.net, d3e54v103j8qbb.cloudfront.net |
| Germany | 11.3% | 15.4% | 16.1% | 16.6% | hagen.challenges.cloudflare.com, ad.doubleclick.net, uct.service.usercentrics.eu |
| India | 19.1% | 20.7% | 22.8% | 23.7% | hagen.challenges.cloudflare.com, odd.o99hub.com, ad.doubleclick.net |
| France | 11.0% | 15.9% | 17.0% | 17.3% | hagen.challenges.cloudflare.com, ad.doubleclick.net, s.w.org |
| Italy | 9.3% | 13.7% | 14.6% | 15.0% | hagen.challenges.cloudflare.com, ad.doubleclick.net, s.w.org |
| UK | 9.1% | 17.4% | 18.3% | 18.7% | hagen.challenges.cloudflare.com, ad.doubleclick.net, widget.trustpilot.com |
| Russia | 2.6% | 3.2% | 3.6% | 3.7% | hagen.challenges.cloudflare.com, counter.yadro.ru, top-fwz1.mail.ru |

**组织级**（阻塞主机按公司归并；同一贪心）：

| k | 公司 | 拖累站数 | 累计升 full | full 率变为 |
|---|---|---|---|---|
| 1 | Cloudflare | 3,718 | 3,299 | 13.4% |
| 2 | Google | 7,240 | 3,672 | 13.8% |
| 3 | Microsoft | 5,055 | 3,954 | 14.1% |
| 4 | Amazon | 3,962 | 4,219 | 14.3% |
| 5 | Automattic | 820 | 4,468 | 14.6% |
| 6 | Baidu | 522 | 4,636 | 14.8% |
| 7 | trustpilot.com | 1,325 | 4,733 | 14.9% |
| 8 | twitter.com | 1,037 | 4,819 | 14.9% |
| 9 | o99hub.com | 87 | 4,897 | 15.0% |
| 10 | Shopify | 1,442 | 4,973 | 15.1% |
| 11 | Klaviyo | 1,610 | 5,081 | 15.2% |
| 12 | hotjar.com | 962 | 5,145 | 15.3% |
| 13 | captcha-delivery.com | 74 | 5,209 | 15.3% |
| 14 | TikTok | 1,680 | 5,270 | 15.4% |
| 15 | stripe.com | 406 | 5,334 | 15.5% |

| 国家 | 现 full | 修 1 家后 | 修 3 家后 | 修 5 家后 | 前 3 家 |
|---|---|---|---|---|---|
| Japan | 3.4% | 4.1% | 4.5% | 4.8% | Cloudflare, Google, twitter.com |
| China | 15.5% | 17.2% | 19.2% | 19.9% | Baidu, Cloudflare, trs.cn |
| Korea | 9.5% | 12.0% | 12.2% | 12.4% | Cloudflare, Automattic, Google |
| USA | 10.5% | 14.9% | 15.7% | 16.3% | Cloudflare, Google, Amazon |
| Germany | 11.3% | 15.4% | 16.3% | 16.9% | Cloudflare, Google, consentmanager.net |
| India | 19.1% | 20.7% | 22.7% | 24.3% | Cloudflare, Google, Microsoft |
| France | 11.0% | 15.9% | 16.8% | 17.4% | Cloudflare, Google, Automattic |
| Italy | 9.3% | 13.7% | 14.5% | 15.1% | Cloudflare, Google, Automattic |
| UK | 9.1% | 17.4% | 18.3% | 19.2% | Cloudflare, Google, Amazon |
| Russia | 2.6% | 3.2% | 3.6% | 3.7% | Cloudflare, yadro.ru, VK |

## 11. apex 陷阱：论文口径 full/partial 的站里，用户敲的裸域名（apex）无 AAAA

落地主机（多为 www.）有 AAAA 而 apex 没有 → IPv6-only 用户在地址栏敲 example.com 到不了；apex 有 A 无 AAAA 才是 IPv6 特有的陷阱，apex 完全无地址（www-only 站）对 IPv4 用户同样不可达，分列。

| 国家 | full 站 | apex 有 A 无 AAAA | apex 无地址 | partial 站 | apex 有 A 无 AAAA | apex 无地址 |
|---|---|---|---|---|---|---|
| Japan | 336 | 11.6% | 17.9% | 1,153 | 22.3% | 20.2% |
| China | 1,491 | 5.8% | 30.4% | 1,545 | 17.3% | 19.8% |
| Korea | 941 | 8.5% | 1.7% | 972 | 11.7% | 1.1% |
| USA | 1,050 | 21.9% | 2.8% | 2,760 | 37.1% | 0.5% |
| Germany | 1,128 | 11.3% | 1.2% | 2,891 | 24.1% | 0.2% |
| India | 1,898 | 7.3% | 2.5% | 2,131 | 20.4% | 0.9% |
| France | 1,099 | 14.1% | 1.4% | 2,727 | 23.6% | 0.3% |
| Italy | 931 | 10.6% | 1.5% | 2,420 | 23.4% | 0.9% |
| UK | 913 | 18.8% | 1.5% | 3,569 | 30.9% | 0.5% |
| Russia | 257 | 2.7% | 1.2% | 425 | 4.7% | 0.5% |
| ALL | 10,044 | 11.3% | 6.6% | 20,593 | 24.9% | 3.1% |

## 12. 平台化：建站平台 / SaaS 指纹 × IPv6（平台替站长做了决定）

| 国家 | 平台站占比 | 平台站 AAAA | 平台站 full | 非平台站 AAAA | 非平台站 full | top 平台（占该国比 / 其 AAAA 率） |
|---|---|---|---|---|---|---|
| Japan | 7.5% | 24.6% | 0.4% | 14.2% | 3.7% | Shopify 2.8% / 35.1%; WordPress (self-hosted) 2.0% / 14.4%; Hatena (JP) 1.9% / 10.4%; WordPress.com 1.8% / 22.5% |
| China | 0.7% | 49.2% | 0.0% | 31.4% | 15.6% | WordPress (self-hosted) 0.4% / 25.0%; WordPress.com 0.3% / 69.2%; Shopify 0.2% / 50.0%; Webflow 0.1% / 20.0% |
| Korea | 13.7% | 3.9% | 0.3% | 21.7% | 10.9% | Cafe24 (KR) 10.8% / 1.0%; Imweb (KR) 1.3% / 1.6%; Wix 0.4% / 6.8%; Shopify 0.3% / 44.8% |
| USA | 15.1% | 48.9% | 0.9% | 36.3% | 12.4% | Shopify 6.4% / 55.8%; HubSpot CMS 3.0% / 47.0%; Webflow 2.7% / 74.4%; WordPress.com 1.5% / 20.3% |
| Germany | 9.9% | 49.8% | 0.5% | 39.2% | 12.5% | Shopify 8.2% / 48.0%; WordPress (self-hosted) 0.9% / 33.3%; Webflow 0.6% / 74.6%; WordPress.com 0.5% / 56.9% |
| India | 12.5% | 40.7% | 3.1% | 40.4% | 21.5% | Shopify 7.1% / 43.3%; WordPress.com 1.6% / 49.0%; GoDaddy Builder 1.5% / 5.2%; WordPress (self-hosted) 1.2% / 41.7% |
| France | 9.7% | 55.1% | 0.4% | 36.5% | 12.3% | Shopify 6.8% / 55.7%; WordPress (self-hosted) 1.3% / 33.6%; Webflow 1.0% / 72.7%; WordPress.com 1.0% / 45.9% |
| Italy | 10.3% | 47.9% | 1.0% | 31.9% | 10.4% | Shopify 7.5% / 52.8%; WordPress (self-hosted) 1.7% / 26.6%; WordPress.com 1.6% / 29.3%; HubSpot CMS 0.4% / 34.9% |
| UK | 15.5% | 50.8% | 0.5% | 43.7% | 10.8% | Shopify 11.4% / 52.1%; HubSpot CMS 1.1% / 48.2%; Webflow 1.1% / 79.2%; WordPress.com 1.0% / 37.9% |
| Russia | 12.1% | 3.9% | 0.1% | 7.3% | 2.9% | Bitrix (RU) 7.2% / 4.0%; Tilda (RU) 4.2% / 2.4%; WordPress (self-hosted) 0.4% / 0.0%; WordPress.com 0.4% / 16.7% |
| ALL | 10.7% | 36.2% | 0.8% | 30.2% | 11.3% | Shopify 5.1% / 50.3%; Cafe24 (KR) 1.1% / 1.0%; WordPress (self-hosted) 1.0% / 28.6%; WordPress.com 1.0% / 34.2% |

| 平台 | 站数 | AAAA | full | partial |
|---|---|---|---|---|
| Shopify | 5,069 | 50.3% | 0.8% | 49.5% |
| Cafe24 (KR) | 1,078 | 1.0% | 0.0% | 1.0% |
| WordPress (self-hosted) | 1,040 | 28.6% | 3.6% | 25.0% |
| WordPress.com | 980 | 34.2% | 0.1% | 34.1% |
| Bitrix (RU) | 729 | 4.3% | 0.1% | 4.1% |
| Webflow | 675 | 72.6% | 0.1% | 72.4% |
| HubSpot CMS | 614 | 45.9% | 1.6% | 44.3% |
| Tilda (RU) | 418 | 2.4% | 0.0% | 2.4% |
| GoDaddy Builder | 219 | 6.8% | 0.0% | 6.8% |
| Hatena (JP) | 194 | 10.3% | 0.0% | 10.3% |
| Wix | 187 | 6.4% | 0.5% | 5.9% |
| Imweb (KR) | 129 | 1.6% | 0.0% | 1.6% |
| Blogger | 109 | 78.0% | 27.5% | 50.5% |
| Framer | 106 | 15.1% | 0.9% | 14.2% |
| Squarespace | 87 | 5.7% | 0.0% | 5.7% |

