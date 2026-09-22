# 深挖分析候选 — 会议决策清单（2026-09-19）

> 导师要求：硕士实验要有更深、能对上文献的分析。以下每项都已有数据/数字，会上决定**哪些进论文主线**。
> 数字出处：`results/structure/<run>/report.md`、`docs/findings.md` A12–A23。

## 已完成、可直接进论文（按建议优先级）

| # | 发现 | 一句话数字 | 文献锚点 | findings |
|---|---|---|---|---|
| 1 | **反事实修复排序**：一个 Cloudflare 主机名压住全球榜 5,243 站 | 修 `hagen.challenges.cloudflare.com` 一个 → Tranco full 15.7% → **22.0%**；四家公司（CF/Google/MS/Amazon）→ 23.2% | Kashaf et al. IMC'20（第三方依赖集中） | A14 |
| 2 | **代理式 IPv6**：东亚的 IPv6 是 Cloudflare 进口的 | 韩国 AAAA 站 87% 在 CF，本土托管 AAAA **3.0%**；日本 8.8%；中国 69% 本土（政策） | Zembruzki NOMS'22 / Moura IMC'20（托管集中） | A12 |
| 3 | **Cloudflare 主动关闭率**：能测出的唯一「抵触」指标 | CF 站主动关 IPv6：日本 **20.2%**、美国 18.1%、俄罗斯 5.9% | — （新指标） | A12 |
| 4 | **full 是小站现象**：full 率随依赖数指数下降 | >20 主机 0.3%，>50 主机 0% ；full 站依赖中位数 2 | 对原论文分类法的方法论批评 | A13 |
| 5 | **apex 陷阱**：IPv6-full 但裸域名到不了 | full 站 apex 有 A 无 AAAA **11.3%**（美 21.9%、英 18.8%） | Zirngibl IMC'23（HTTPS/SVCB） | A20 |
| 6 | **平台化**：IPv6 由十来家平台决定 | Cafe24 托管韩国 10.8% 站、AAAA 1.0%；平台站 full **0.8%** vs 11.3% | — （新角度） | A21 |
| 7 | **公共部门与强制令** | gov.cn 67% vs go.kr 0.5%、gov.in 10%、nhs.uk 14% | 政策文献（OMB M-21-07 / 中国 2017&2021 / 印 DoT 2010） | A15 |
| 8 | **本土第三方生态** | hm.baidu.com 无 AAAA 拖住 27% 中国站；俄 mail.ru | Iordanou IMC'18（跨境追踪） | A16 |
| 9 | **不可达前缀聚类** | 中国移动 2409:8c6a::/32 上 52 站 33 站从日本不可达；俄 Timeweb 25/69 | — | A17 |
| 10 | **软失败 / 爬虫偏差** | 中国 39% 成功站非 2xx；美英 4xx 20% | Zeber WWW'20 / Jueckstock WWW'21 | A18 |

## 已完成的两项实验（2026-09-19 启动，09-22 出结果）

| # | 实验 | 状态 | 回答什么 |
|---|---|---|---|
| 11 | **IPv6-only 客户端实测**（6,000 站，双栈 vs IPv4 阻断） | ✅ 完成：「full」站 **13%** 打不开（apex 陷阱实测：apex 无 AAAA 的站仅 19.7% 能开）；partial 站 98.6% 有资源实际失败、93% 功能性资源，但可见文本量几乎不变（<50% 的仅 2.2%）；实际失败主机 90% 被 DNS 口径预测到 | findings A23；RFC 6586 |
| 12 | **DNS 链 + MX 三层就绪度**（301k 主机 + 99k 域） | ✅ 完成：韩国 **59.5%** 的头部域名 IPv6-only 解析不到（Naver/Daum/Kakao/Gabia/Cafe24 的 NS 无 AAAA）、俄 42.6%、日 32%；有 AAAA 的站 6.1% 解析不到；MX 有 AAAA 45% > 网页 31%（邮件外包给 Google/MS） | findings A22；Streibelt PAM'23 |

## 待决定（需要投入）

| # | 方向 | 成本 | 价值 |
|---|---|---|---|
| 13 | IP→ASN 正式化（pyasn + RouteViews RIB）把 #2 扩到全部托管商 | ✅ 2026-09-21（lsh，findings A25：十国 65% AAAA 首页在 Cloudflare；本土 AS 上的站 AAAA 率 11% vs 外来 47%，韩国本土 0%；Amazon 托管日本 33% 站仅 12% AAAA；`results/asn/`、`figures/asn_providers_*.pdf`；Tranco 两队列同跑：CF 发布 70%、美国注册 AS 85%） | 论文级"谁在提供各国 IPv6"表 |
| 14 | 纵向转移归因（作者三轮 + 我们三轮：full↔partial 的变化归到第一方 / 第三方 / 依赖集变化） | 1 天，零新测量 | "IPv6 增长是运营者做的还是 CDN 迁移带来的" |
| 15 | 供需缺口：网站侧 AAAA 率 vs APNIC/Google 用户侧采用率（日本用户 ~50% vs 网站 15%） | ✅ 2026-09-21（lsh，findings A24：ρ = 0.60；日本供需比 0.27；意/韩网站侧反超；`figures/supply_demand_*.pdf`） | 一张图讲清十国 |
| 16 | ~~本地轮（9 国 VPS + 中国境内）：双 vantage 差异~~ | ❌ 取消（2026-09-21 导师决定） | geo 维度仅剩 jp-home 第二 vantage 复核（A7） |

## 需要导师拍板

1. 论文主线选哪条：A「非二元视角的国别复现 + 三层口径」 vs B「IPv6 的决策权已从站长转移到平台/CDN（#1/#2/#3/#6 一条线）」 vs C「IPv6-only 可用性（#5/#11/#12 一条线）」。
2. 是否把 #1 的结果通知 Cloudflare（负责任披露式的沟通）。
3. #13–#15 做哪几个。

---

# Deep-analysis candidates — decision list for the meeting (2026-09-19)

> Advisor's guidance: the master's experiment should carry deeper, literature-anchored analysis. Every item below already has numbers; the meeting decides which go into the paper's main line. Sources: `results/structure/<run>/report.md`, `docs/findings.md` A12–A23.

## Done, paper-ready (suggested priority)

| # | Finding | Headline number | Literature anchor | findings |
|---|---|---|---|---|
| 1 | **Counterfactual fix ranking**: one Cloudflare hostname holds back 5,243 sites | fixing `hagen.challenges.cloudflare.com` alone: Tranco full 15.7% → **22.0%**; four companies (CF/Google/MS/Amazon) → 23.2% | Kashaf et al. IMC'20 (third-party dependency concentration) | A14 |
| 2 | **IPv6 by proxy**: East Asia's IPv6 is imported via Cloudflare | Korea: 87% of AAAA sites on CF, non-CF hosting AAAA **3.0%**; Japan 8.8%; China 69% native (policy) | Zembruzki NOMS'22 / Moura IMC'20 (hosting centralization) | A12 |
| 3 | **Cloudflare opt-out rate**: the only measurable "active resistance" signal | CF customers who switched IPv6 off: Japan **20.2%**, USA 18.1%, Russia 5.9% | — (new metric) | A12 |
| 4 | **"Full" is a small-site phenomenon**: full rate decays exponentially with dependency count | >20 hosts 0.3%, >50 hosts 0%; median deps of full sites = 2 | methodological critique of the paper's classification | A13 |
| 5 | **Apex trap**: IPv6-full yet unreachable by typing the bare domain | full sites whose apex has A but no AAAA: **11.3%** (USA 21.9%, UK 18.8%) | Zirngibl IMC'23 (HTTPS/SVCB records) | A20 |
| 6 | **Platformization**: IPv6 is decided by ~a dozen site builders | Cafe24 hosts 10.8% of Korean sites at 1.0% AAAA; platform sites full **0.8%** vs 11.3% | — (new angle) | A21 |
| 7 | **Public sector and mandates** | gov.cn 67% vs go.kr 0.5%, gov.in 10%, nhs.uk 14% | policy documents (OMB M-21-07 / China 2017 & 2021 / India DoT 2010) | A15 |
| 8 | **Domestic third-party ecosystems** | hm.baidu.com (no AAAA) drags 27% of Chinese sites; mail.ru in Russia | Iordanou IMC'18 (cross-border tracking) | A16 |
| 9 | **Unreachable-prefix clusters** | China Mobile 2409:8c6a::/32: 33 of 52 sites unreachable from Japan; Timeweb (RU) 25/69 | — | A17 |
| 10 | **Soft failures / crawler bias** | China: 39% of "successful" loads non-2xx; USA/UK 4xx 20% | Zeber WWW'20 / Jueckstock WWW'21 | A18 |

## Two experiments launched 2026-09-19, results 2026-09-22

| # | Experiment | Status | Question answered |
|---|---|---|---|
| 11 | **IPv6-only client experiment** (6,000 sites, dual-stack vs IPv4-rejected) | ✅ done: **13%** of "full" sites do not open at all (apex trap measured: only 19.7% of apex-without-AAAA sites load); 98.6% of partial sites have real resource failures, 93% functional resources, yet visible text is almost unchanged (<50% for only 2.2%); 90% of failing hosts were predicted by the DNS view | findings A23; RFC 6586 |
| 12 | **DNS chain + MX three-layer readiness** (301k hosts + 99k domains) | ✅ done: **59.5%** of Korea's top domains cannot be resolved IPv6-only (Naver/Daum/Kakao/Gabia/Cafe24 NS lack AAAA), Russia 42.6%, Japan 32%; 6.1% of AAAA sites unresolvable; MX with AAAA 45% > web 31% (mail outsourced to Google/MS) | findings A22; Streibelt PAM'23 |

## To decide (need investment)

| # | Direction | Cost | Value |
|---|---|---|---|
| 13 | Formal IP→ASN (pyasn + RouteViews RIB) extending #2 to all hosters | ✅ 2026-09-21 (lsh, findings A25: Cloudflare originates 65% of AAAA home pages across the ten countries; AAAA rate 11% on domestic ASes vs 47% on foreign, Korea domestic 0%; Amazon hosts 33% of Japan's sites at 12% AAAA; `results/asn/`, `figures/asn_providers_*.pdf`) | paper-grade "who provides each country's IPv6" table |
| 14 | Attribution of longitudinal transitions (authors' 3 rounds + ours: full↔partial changes attributed to first-party / third-party / dependency-set changes) | 1 day, no new measurement | "is IPv6 growth operators' work or CDN migration?" |
| 15 | Supply–demand gap: website-side AAAA vs APNIC/Google user-side adoption (Japan users ~50% vs sites 15%) | ✅ 2026-09-21 (lsh, findings A24: ρ = 0.60; Japan supply/demand 0.27; Italy/Korea sites exceed users; `figures/supply_demand_*.pdf`) | one figure that explains ten countries |
| 16 | ~~Local rounds (9 VPSs + China in-country): dual-vantage differences~~ | ❌ cancelled (advisor, 2026-09-21) | geo dimension reduced to the jp-home second-vantage check (A7) |

## Decisions for the advisor

1. Main storyline: A "non-binary replication across countries + three scopes" vs B "the IPv6 decision has moved from webmasters to platforms/CDNs (#1/#2/#3/#6)" vs C "IPv6-only usability (#5/#11/#12)".
2. Whether to notify Cloudflare about #1 (responsible-disclosure-style note).
3. Which of #13–#15 to pursue.
