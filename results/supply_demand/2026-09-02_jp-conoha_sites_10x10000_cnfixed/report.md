# 供需缺口：网站侧 IPv6 vs 用户侧 IPv6 采用率（2026-09-02_jp-conoha_sites_10x10000_cnfixed）

> 生成：`code/analysis/supply_demand.py --run 2026-09-02_jp-conoha_sites_10x10000_cnfixed --as-of 2026-09-06`；用户侧数据 `data/external/user-side-ipv6-20260921/`（APNIC 30 日平滑取 2026-09-06；Google as-of 2026-09-18；Cloudflare Radar 28 天窗口 2026-08-24..2026-09-21，人类流量）。

网站侧 = 首页有 AAAA 的成功站占比（论文口径 full+partial）；用户侧 = 三源中位数，[min, max] 为三源极差。flag：`apnic_low_sample` = APNIC 30 日累计样本 < 1,000,000；`sources_disagree` = 三源极差 > 20pp。

| 国家 | APNIC capable | Google native | Radar 请求占比 | **用户侧（中位数）** [min, max] | 网站 AAAA | 网站 full | C 口径 full | **缺口 pp** | 供/需 | flag |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| France | 84.5 | 86.3 | 67.1 | **84.5** [67.1, 86.3] | 38.3 | 11.0 | 34.3 | **46.2** | 0.45 |  |
| Germany | 71.8 | 75.6 | 56.4 | **71.8** [56.4, 75.6] | 40.2 | 11.3 | 34.5 | **31.6** | 0.56 |  |
| India | 78.8 | 68.4 | 71.0 | **71.0** [68.4, 78.8] | 40.5 | 19.1 | 37.9 | **30.6** | 0.57 |  |
| Japan | 61.0 | 56.4 | 52.0 | **56.4** [52.0, 61.0] | 15.0 | 3.4 | 12.2 | **41.4** | 0.27 |  |
| USA | 61.2 | 55.5 | 49.5 | **55.5** [49.5, 61.2] | 38.2 | 10.5 | 32.2 | **17.4** | 0.69 |  |
| UK | 52.8 | 52.4 | 38.2 | **52.4** [38.2, 52.8] | 44.8 | 9.1 | 40.8 | **7.6** | 0.86 |  |
| China | 50.3 | 7.9 | 35.4 | **35.4** [7.9, 50.3] | 31.5 | 15.5 | 28.3 | **4.0** | 0.89 | sources_disagree |
| Italy | 18.4 | 17.9 | 16.8 | **17.9** [16.8, 18.4] | 33.5 | 9.3 | 30.7 | **-15.6** | 1.87 |  |
| Korea | 27.9 | 17.5 | 17.0 | **17.5** [17.0, 27.9] | 19.3 | 9.5 | 18.4 | **-1.8** | 1.10 |  |
| Russia | 2.9 | 79.6 | 7.4 | **7.4** [2.9, 79.6] | 6.8 | 2.6 | 6.3 | **0.6** | 0.92 | apnic_low_sample;sources_disagree |

## 相关（n = 10 国）

| 样本 | n | 用户侧 × 网站 AAAA：Pearson r | Spearman ρ | 用户侧 × 网站 full：Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|
| 全部 | 10 | 0.64 | 0.60 | 0.42 | 0.53 |
| 剔除 flag 国 | 8 | 0.46 | 0.36 | 0.33 | 0.57 |

## 读法

- 用户侧与网站侧只有中等程度的秩相关（AAAA：Spearman ρ = 0.60，n = 10；剔除 flag 国 0.36，n = 8），接入侧普及解释不了内容侧的国别差异。
- 供/需比最低：**Japan**（0.27：用户侧 56.4% 的普及只换来 15.0% 的头部网站 AAAA）。
- 缺口最大：**France**（用户侧 84.5% vs 网站 AAAA 38.3%，缺口 46.2 pp，供/需 0.45）。
- 网站侧反超用户侧：**Italy**（33.5% > 17.9%）、**Korea**（19.3% > 17.5%） —— 头部站点挂在全球 CDN 上，IPv6 供给不依赖本国接入网（对照 findings A12 代理式 IPv6）。
- 用户侧来源失真说明：APNIC 俄罗斯日样本约 2k（其他国家 0.4–5M），Google Ads 2022 年起不在俄投放；Google 分国家统计在中国（7.9%）与俄罗斯（79.6%）为服务可达性伪影（Google 在华被封、在俄流量经少数网络）。取三源中位数后这两国分别落到 Radar/APNIC 的值上；表中保留三源原值供核对。
- 图：`figures/supply_demand_2026-09-02_jp-conoha_sites_10x10000_cnfixed.pdf|png`（(a) 哑铃：每国用户侧 vs 网站侧；(b) 散点 + y=x）。

## 来源

- APNIC Labs, *IPv6 measurement* (v6economy time series) https://stats.labs.apnic.net/ipv6 — re-use with attribution permitted.
- Google, *IPv6 Statistics — Per-Country IPv6 adoption* https://www.google.com/intl/en/ipv6/statistics.html
- Cloudflare Radar, *Adoption & Usage — IPv4 vs. IPv6* https://radar.cloudflare.com/adoption-and-usage
