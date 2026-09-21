# SOURCE

用户侧 IPv6 采用率（十国），供 `code/analysis/supply_demand.py`（候选 #15 供需缺口）使用。
三个独立来源，分析取**中位数**、报告极差；抓取脚本 `code/analysis/fetch_user_side_ipv6.py`。

| 文件 | 来源 | 口径 | 日期 | 许可 / 引用 |
|---|---|---|---|---|
| `apnic_v6economy_daily.csv`（raw/ 下原始 JSON 不入库） | APNIC Labs IPv6 measurement, per-economy 时间序列 `https://data1.labs.apnic.net/v6stats/v6economy/<CC>.json`（格式说明 `https://data1.labs.apnic.net/ipv6-data-format.html`） | 广告投放测量：IPv6-capable / IPv6-preferred 用户占比；raw 与 30 日平滑 | 2013-10-08 → 2026-09-18，每日；下载 2026-09-21；写出最近 400 天 | "(C) APNIC Pty/Ltd. re-use with attribution permitted"；引用 APNIC Labs, https://stats.labs.apnic.net/ipv6 |
| `google_per_country.csv` | Google IPv6 Statistics 分国家数据文件 `https://www.google.com/intl/en_ALL/ipv6/statistics/data/worldmap.js`（页面 https://www.google.com/intl/en/ipv6/statistics.html） | 访问 Google 的用户中 Native IPv6 占比 | 文件头 "as of 2026-09-18"；下载 2026-09-21 | 引用 Google IPv6 Statistics |
| `cloudflare_radar.csv` | Cloudflare Radar "Adoption & Usage → IPv4 vs. IPv6"（https://radar.cloudflare.com/adoption-and-usage/<cc>） | 到 Cloudflare 的 **人类** HTTP 请求中 IPv6 占比，28 天窗口 | 2026-08-24 → 2026-09-21；记录 2026-09-21 | Cloudflare Radar 数据 CC BY-NC 4.0；引用 Cloudflare Radar |

Cloudflare Radar 的读取方法：页面为 Remix 客户端渲染，图表数据来自同源接口
`https://radar.cloudflare.com/charts/IpVersionXY/fetch?dateRange=28d&location=<cc>&botClass=LIKELY_HUMAN`
（返回 `legend.IPv6` 即图例百分比）。该接口受 bot 挑战保护，curl/脚本直接访问返回 403，
因此在浏览器内用页面上下文 `fetch()` 读取后手工落盘（`method` 列记录接口与参数）；
有 Cloudflare API token 时 `fetch_user_side_ipv6.py` 会改走官方 API
`radar/http/summary/ip_version`（设置环境变量 `CF_RADAR_TOKEN`）。

## 已知失真（分析中用中位数规避，表中保留原值）

- **APNIC 俄罗斯**：日样本约 2k（其他国家 0.4–5M），Google Ads 2022-03 起不在俄投放，值（1–3%）不可用。
- **Google 中国 7.9%、俄罗斯 79.6%**：Google 在华被封、在俄流量经少数网络出境，均为服务可达性伪影。
- **Radar 口径不同**：按 HTTP 请求计（非用户计），且只覆盖 Cloudflare 客户流量；各国系统性略低于 APNIC。
