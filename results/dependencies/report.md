# 依赖分类报告：谁在拖 IPv6 的后腿

分类表：`data/processed/dep_categories.csv`（VT 具体类 > CURATED > EasyList > 主机名 token > VT other > uncategorized；VT-only 口径 = 只认 vt_fqdn/vt_etld1 来源，其余记 uncategorized，用于对齐原论文只用 VirusTotal 的做法）。依赖集合与 classify.py 一致：首页+5内链、每主机取首行、排除重定向跳；只统计成功站。

## 1. partial 站的 IPv4-only 第三方阻塞者按类别（复现原论文 §4.3 Fig. 9）

原论文只对 span ≥ 100 站的 396 个重击域分类（ads ≈175、IT ≈70、trackers/CDN/analytics 各 ≈25，findings C10）；本表对全部阻塞者分类，并单列重击主机数便于对照。

### 2026-08-28_jp-conoha_tranco100k-20241016

成功站 82,006，partial 24,085；partial 站的 IPv4-only 第三方阻塞对 337,257（唯一主机 22,169，其中 span ≥ 100 站的重击主机 534）。

| 类别 | 阻塞对 | 占比 | 唯一主机 | 重击主机(≥100站) | VT-only 口径占比 |
|---|---|---|---|---|---|
| ads_tracking | 269,771 | 80.0% | 8,009 | 449 | 18.8% |
| analytics | 2,057 | 0.6% | 419 | 4 | 0.3% |
| social | 5,745 | 1.7% | 292 | 13 | 1.0% |
| security | 5,484 | 1.6% | 9 | 1 | 0.0% |
| cdn_hosting | 12,927 | 3.8% | 1,585 | 25 | 2.6% |
| media_fonts | 2,358 | 0.7% | 251 | 6 | 0.2% |
| search_portal | 988 | 0.3% | 123 | 1 | 0.3% |
| other | 14,381 | 4.3% | 3,465 | 27 | 3.3% |
| uncategorized | 23,546 | 7.0% | 8,016 | 8 | 73.4% |

拖累最多的 15 个主机（drag = 出现在多少个 partial 站的阻塞者里）：

| 主机 | drag | 类别 | 来源 |
|---|---|---|---|
| ad.doubleclick.net | 6,299 | ads_tracking | vt_fqdn |
| hagen.challenges.cloudflare.com | 5,187 | security | curated |
| cm.g.doubleclick.net | 4,065 | ads_tracking | vt_fqdn |
| match.adsrvr.org | 3,194 | ads_tracking | easylist |
| www.clarity.ms | 3,164 | ads_tracking | vt_etld1 |
| ib.adnxs.com | 2,618 | ads_tracking | vt_fqdn |
| px4.ads.linkedin.com | 2,383 | ads_tracking | easylist |
| dpm.demdex.net | 2,109 | ads_tracking | easylist |
| pixel.rubiconproject.com | 2,072 | ads_tracking | easylist |
| id5-sync.com | 1,926 | ads_tracking | easylist |
| pixel.tapad.com | 1,819 | ads_tracking | easylist |
| image2.pubmatic.com | 1,808 | ads_tracking | easylist |
| us-u.openx.net | 1,744 | ads_tracking | easylist |
| dsum-sec.casalemedia.com | 1,702 | ads_tracking | easylist |
| www.temu.com | 1,692 | ads_tracking | easylist |

### 2026-08-31_jp-conoha_tranco100k-20260827

成功站 82,887，partial 24,849；partial 站的 IPv4-only 第三方阻塞对 304,839（唯一主机 22,124，其中 span ≥ 100 站的重击主机 515）。

| 类别 | 阻塞对 | 占比 | 唯一主机 | 重击主机(≥100站) | VT-only 口径占比 |
|---|---|---|---|---|---|
| ads_tracking | 238,451 | 78.2% | 7,971 | 429 | 18.7% |
| analytics | 2,449 | 0.8% | 411 | 4 | 0.4% |
| social | 5,468 | 1.8% | 274 | 14 | 1.1% |
| security | 6,053 | 2.0% | 9 | 2 | 0.0% |
| cdn_hosting | 12,399 | 4.1% | 1,562 | 26 | 2.8% |
| media_fonts | 2,134 | 0.7% | 250 | 6 | 0.2% |
| search_portal | 1,060 | 0.3% | 125 | 2 | 0.3% |
| other | 13,834 | 4.5% | 3,453 | 24 | 3.5% |
| uncategorized | 22,991 | 7.5% | 8,069 | 8 | 72.8% |

拖累最多的 15 个主机（drag = 出现在多少个 partial 站的阻塞者里）：

| 主机 | drag | 类别 | 来源 |
|---|---|---|---|
| ad.doubleclick.net | 6,108 | ads_tracking | vt_fqdn |
| hagen.challenges.cloudflare.com | 5,690 | security | curated |
| cm.g.doubleclick.net | 3,669 | ads_tracking | vt_fqdn |
| www.clarity.ms | 3,178 | ads_tracking | vt_etld1 |
| match.adsrvr.org | 2,839 | ads_tracking | easylist |
| ib.adnxs.com | 2,408 | ads_tracking | vt_fqdn |
| px4.ads.linkedin.com | 2,193 | ads_tracking | easylist |
| dpm.demdex.net | 1,890 | ads_tracking | easylist |
| pixel.rubiconproject.com | 1,813 | ads_tracking | easylist |
| id5-sync.com | 1,648 | ads_tracking | easylist |
| www.googleadservices.com | 1,593 | ads_tracking | vt_etld1 |
| pixel.tapad.com | 1,577 | ads_tracking | easylist |
| image2.pubmatic.com | 1,544 | ads_tracking | easylist |
| analytics.tiktok.com | 1,541 | social | vt_etld1 |
| us-u.openx.net | 1,519 | ads_tracking | easylist |

### 2026-09-02_jp-conoha_sites_10x10000_cnfixed

成功站 99,448，partial 20,593；partial 站的 IPv4-only 第三方阻塞对 200,613（唯一主机 19,112，其中 span ≥ 100 站的重击主机 366）。

| 类别 | 阻塞对 | 占比 | 唯一主机 | 重击主机(≥100站) | VT-only 口径占比 |
|---|---|---|---|---|---|
| ads_tracking | 139,253 | 69.4% | 5,799 | 296 | 18.8% |
| analytics | 1,107 | 0.6% | 305 | 0 | 0.2% |
| social | 3,371 | 1.7% | 115 | 6 | 1.3% |
| security | 3,936 | 2.0% | 8 | 1 | 0.0% |
| cdn_hosting | 10,838 | 5.4% | 1,178 | 21 | 3.8% |
| media_fonts | 1,534 | 0.8% | 195 | 5 | 0.2% |
| search_portal | 1,926 | 1.0% | 120 | 5 | 1.0% |
| other | 15,015 | 7.5% | 3,342 | 22 | 5.0% |
| uncategorized | 23,633 | 11.8% | 8,050 | 10 | 69.8% |

拖累最多的 15 个主机（drag = 出现在多少个 partial 站的阻塞者里）：

| 主机 | drag | 类别 | 来源 |
|---|---|---|---|
| ad.doubleclick.net | 5,739 | ads_tracking | vt_fqdn |
| hagen.challenges.cloudflare.com | 3,669 | security | curated |
| www.clarity.ms | 3,353 | ads_tracking | vt_etld1 |
| www.googleadservices.com | 2,100 | ads_tracking | vt_etld1 |
| cm.g.doubleclick.net | 2,002 | ads_tracking | vt_fqdn |
| analytics.tiktok.com | 1,628 | social | vt_etld1 |
| static.klaviyo.com | 1,610 | ads_tracking | curated |
| match.adsrvr.org | 1,516 | ads_tracking | easylist |
| static-tracking.klaviyo.com | 1,464 | ads_tracking | curated |
| monorail-edge.shopifysvc.com | 1,409 | cdn_hosting | vt_etld1 |
| ib.adnxs.com | 1,254 | ads_tracking | vt_fqdn |
| fast.a.klaviyo.com | 1,241 | ads_tracking | curated |
| static-forms.klaviyo.com | 1,221 | ads_tracking | curated |
| widget.trustpilot.com | 1,182 | other | curated |
| ct.pinterest.com | 1,026 | ads_tracking | vt_fqdn |

## 2. 分国家对照（10 国轮；三层口径 + 阻塞者构成 + 本土拖累主机）

B-full 下界 = uncategorized 阻塞者按内容算；上界 = 也剔除 uncategorized。「只被广告拖」= partial 站的阻塞者全是 ads_tracking/analytics（B 口径下升为 full）。

### 2026-09-02_jp-conoha_sites_10x10000_cnfixed

| 国家 | 成功站 | A-full(论文) | B-full(内容,下界) | B-full 上界 | C-full(第一方) | partial | 只被广告拖(占partial) | 阻塞对: ads | uncat | cdn | security | other | 拖累前 3 主机 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Germany | 10,004 | 11.3% | 14.5% | 17.6% | 34.5% | 28.9% | 11.0% | 67.8% | 11.5% | 5.5% | 2.2% | 13.1% | ad.doubleclick.net (567), hagen.challenges.cloudflare.com (469), www.clarity.ms (347) |
| UK | 10,003 | 9.1% | 12.2% | 14.3% | 40.8% | 35.7% | 8.5% | 70.1% | 9.0% | 5.7% | 2.4% | 12.8% | ad.doubleclick.net (998), hagen.challenges.cloudflare.com (914), www.clarity.ms (716) |
| France | 10,002 | 11.0% | 14.0% | 16.8% | 34.3% | 27.3% | 10.9% | 71.9% | 10.2% | 5.4% | 2.3% | 10.2% | ad.doubleclick.net (693), hagen.challenges.cloudflare.com (549), www.clarity.ms (373) |
| Italy | 10,000 | 9.3% | 11.7% | 14.7% | 30.7% | 24.2% | 10.0% | 69.2% | 10.4% | 6.9% | 2.3% | 11.2% | ad.doubleclick.net (569), hagen.challenges.cloudflare.com (481), www.clarity.ms (259) |
| USA | 9,986 | 10.5% | 13.5% | 15.6% | 32.2% | 27.6% | 10.9% | 69.0% | 11.5% | 5.5% | 1.8% | 12.2% | ad.doubleclick.net (1,299), www.clarity.ms (608), hagen.challenges.cloudflare.com (522) |
| Russia | 9,985 | 2.6% | 2.9% | 3.8% | 6.3% | 4.3% | 8.0% | 45.2% | 35.0% | 3.7% | 1.9% | 14.3% | top-fwz1.mail.ru (114), counter.yadro.ru (83), vk.com (75) |
| India | 9,958 | 19.1% | 24.1% | 28.3% | 37.9% | 21.4% | 23.7% | 72.6% | 12.4% | 6.5% | 1.2% | 7.3% | ad.doubleclick.net (817), www.clarity.ms (517), www.googleadservices.com (374) |
| Korea | 9,933 | 9.5% | 11.0% | 13.6% | 18.4% | 9.8% | 16.0% | 64.6% | 21.7% | 3.5% | 3.8% | 6.4% | hagen.challenges.cloudflare.com (256), cm.g.doubleclick.net (175), tags.crwdcntrl.net (140) |
| Japan | 9,930 | 3.4% | 4.9% | 5.9% | 12.2% | 11.6% | 12.7% | 75.3% | 10.3% | 3.2% | 0.4% | 10.8% | ad.doubleclick.net (577), s.yimg.jp (434), www.clarity.ms (398) |
| China | 9,647 | 15.5% | 19.1% | 21.7% | 28.3% | 16.0% | 22.8% | 53.2% | 23.0% | 5.8% | 2.5% | 15.4% | hm.baidu.com (445), hagen.challenges.cloudflare.com (156), ad.doubleclick.net (85) |

## 3. 可达性 × 类别：全部第三方依赖（不限 partial 站）的 AAAA 率与 IPv6 TLS 不可达率

单元格 = AAAA 率 / 有 AAAA 者中实测不可达占比（n = 主机×站对）。

| 类别 | jp-conoha_tranco100k-20241016 AAAA率 / 不可达 | jp-conoha_tranco100k-20260827 AAAA率 / 不可达 | jp-conoha_sites_10x10000_cnfixed AAAA率 / 不可达 |
|---|---|---|---|
| ads_tracking | 40.1% / 0.1% (n=1,067,418) | 41.0% / 0.1% (n=951,661) | 44.4% / 0.0% (n=848,356) |
| analytics | 88.4% / 0.0% (n=47,314) | 86.7% / 0.0% (n=45,687) | 93.2% / 0.0% (n=55,043) |
| social | 69.2% / 0.0% (n=43,228) | 69.5% / 0.0% (n=40,497) | 73.3% / 0.0% (n=45,291) |
| security | 56.5% / 0.0% (n=17,956) | 56.6% / 0.0% (n=19,392) | 57.7% / 0.0% (n=14,616) |
| cdn_hosting | 79.0% / 0.0% (n=153,151) | 79.7% / 0.0% (n=149,943) | 80.0% / 0.0% (n=193,702) |
| media_fonts | 85.5% / 0.0% (n=44,325) | 87.0% / 0.0% (n=42,471) | 89.0% / 0.0% (n=55,027) |
| search_portal | 88.4% / 0.0% (n=43,830) | 87.3% / 0.0% (n=41,119) | 75.6% / 0.0% (n=55,639) |
| other | 59.3% / 0.1% (n=100,783) | 59.4% / 0.1% (n=92,398) | 54.5% / 0.2% (n=116,170) |
| uncategorized | 65.1% / 0.2% (n=222,143) | 65.7% / 0.2% (n=212,483) | 59.1% / 0.2% (n=326,669) |

