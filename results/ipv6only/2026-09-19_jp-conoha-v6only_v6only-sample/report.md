# IPv6-only 客户端实验 — 2026-09-19_jp-conoha-v6only_v6only-sample vs 2026-09-19_jp-conoha_v6only-sample_dualstack

样本 5,850 站（双栈轮成功站）。IPv6-only = 同一 VPS、进程级 IPv4 出口 REJECT（net-unreachable），DNS 经本机 stub（可解析 A），协议同双栈轮（首页+5内链、www 回退）。

## 1. 主文档在 IPv6-only 下能否加载（按双栈分类）

| 双栈分类 | 站数 | IPv6-only 加载成功 | 失败原因 top-3 |
|---|---|---|---|
| full | 1,459 | 87.0% | network_unreachable 175, page_timeout 14, connection_refused 1 |
| partial | 3,361 | 76.7% | network_unreachable 750, page_timeout 32 |
| ipv4_only | 1,030 | 3.6% | network_unreachable 989, page_timeout 4 |

**apex 陷阱**（双栈 full/partial 但 apex 无 AAAA：IPv6-only 用户敲裸域名）：

| apex AAAA | 站数 | 加载成功 |
|---|---|---|
| yes | 3,701 | 98.0% |
| no | 1,119 | 19.7% |

## 2. 加载成功的站里资源实际失败情况（按双栈分类 / partial 严重度）

| 组 | 站数 | ≥1 资源失败 | ≥1 功能性资源失败 | 失败资源数中位 | 预测阻塞者命中率(失败∩预测/失败) | 预测覆盖率(失败∩预测/预测) | 文本量比值中位 | 文本量<50% |
|---|---|---|---|---|---|---|---|---|
| full | 1,269 | 8.5% | 6.1% | 0 | 2.8% | 80.0% | 1.00 | 0.3% |
| partial | 2,579 | 98.6% | 93.4% | 2 | 89.9% | 39.7% | 1.00 | 2.2% |
| partial/functional | 1,736 | 99.5% | 99.5% | 2 | 92.1% | 39.7% | 1.00 | 2.5% |
| partial/decorative | 497 | 95.4% | 68.6% | 2 | 80.8% | 44.8% | 1.00 | 0.4% |
| partial/unknown | 346 | 98.6% | 98.3% | 2 | 85.3% | 36.3% | 1.00 | 3.0% |

## 3. IPv6-only 下实际失败最多的主机

| 主机 | 失败站数 |
|---|---|
| ad.doubleclick.net | 548 |
| hagen.challenges.cloudflare.com | 489 |
| www.clarity.ms | 310 |
| www.googleadservices.com | 192 |
| analytics.tiktok.com | 144 |
| cm.g.doubleclick.net | 126 |
| static.klaviyo.com | 116 |
| widget.trustpilot.com | 108 |
| monorail-edge.shopifysvc.com | 102 |
| s.yimg.jp | 86 |
| static.ads-twitter.com | 73 |
| s.w.org | 65 |
| platform.twitter.com | 65 |
| ct.pinterest.com | 65 |
| static.hotjar.com | 57 |
| px4.ads.linkedin.com | 57 |
| error-analytics-sessions-production.shopifysvc.com | 56 |
| d.line-scdn.net | 51 |
| id5-sync.com | 51 |
| www.paypal.com | 51 |

## 4. 分国家：主文档加载率（AAAA 站）与 partial 站功能性失败率

| 国家 | AAAA 站 | 加载成功 | partial 站 | ≥1 功能性失败 | 文本量<50% |
|---|---|---|---|---|---|
| Japan | 477 | 79.0% | 305 | 97.0% | 2.8% |
| China | 438 | 83.1% | 229 | 91.7% | 2.2% |
| Korea | 472 | 90.0% | 220 | 91.8% | 2.8% |
| USA | 494 | 64.8% | 215 | 97.7% | 1.9% |
| Germany | 495 | 77.6% | 276 | 93.1% | 1.8% |
| India | 496 | 84.9% | 219 | 91.8% | 3.8% |
| France | 490 | 78.4% | 287 | 93.4% | 0.4% |
| Italy | 490 | 80.2% | 287 | 93.7% | 0.4% |
| UK | 488 | 73.8% | 277 | 97.1% | 2.6% |
| Russia | 480 | 87.5% | 264 | 85.6% | 4.0% |

