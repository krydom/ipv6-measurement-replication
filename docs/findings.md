# 发现与论点清单（living document）

> 论文 / report / sync 的素材库：每条 = 主张 + 证据 + 数据位置 + 成熟度。
> **每次有新证据就更新本文件并随 push 同步**。
> 成熟度：✅ 已确证 ｜ 🟡 初步（pilot/部分数据） ｜ ⬜ 待全量验证
> 对原论文的讨论一律采取"边界/扩展空间"的口吻，不做未核实的指摘。

## A. 我们的新发现（候选论文卖点）

### A1. 🟡 AAAA-but-unreachable：纸面 IPv6 与实测可达的差距

- **主张**：发布了 AAAA ≠ IPv6 真的可用；差距的大小与地理分布是原论文方法看不见的。
- **证据（pilot，200 站）**：站点级 0/36；host 级 717 个有 AAAA 的域名中 1 个不可达
  —— `webquotepic.eastmoney.com`（中国站资源，从日本 IPv6 TLS 握手失败）。
  差距很小本身也是发现（"纸面声明基本诚实"），但唯一反例恰好是中国站资源、
  待中国本地 vantage 交叉验证 → 可能是 geo 相关的第一个实证。
- **证据（Tranco 100k，2026-08；http 补测后、http 入口站不计）**：固定队列站点级 **258 站**首页有 AAAA
  但 IPv6 TLS 从日本不可达（占有 AAAA 站的 0.7%）；reach 口径 full 14.2% vs dns 口径 14.6%。
- **证据（10 国轮）**：中国 **251** 站，其余国家 7–67（A3）。
- **口径注记**：IPv6 可达探测 = TCP:443 + TLS(SNI)；仅 http 可达的站探测不适用（`class_reach = n/a_http`，
  不计入 ABU）——未处理时 http 补测会把 ABU 从 240 抬到 359（伪影）。
- **数据**：`results/2026-08-28_jp-conoha_tranco100k-20241016/summary_by_country.csv`。

### A2. ✅ vantage 与网站类别交互：政府站从日本测的可见性因国而异

- **主张**：单一观测点的"损耗率/可达性"结论不可外推；政府站尤其依赖 vantage。
- **证据（10 国日本轮正式版，flags=government）**：**印度政府站损耗 33.6%**（非政府 7.5%）、
  中国政府站 19.8%（非政府 11.3%）——从日本访问的 geo/超时问题集中在政府门户。
  反向惊喜：**中国政府站首页 AAAA 67.5% / full 41.9%**（非政府 27.1% / 12.3%），
  美国政府站 56.1% / 22.8%——**政府 IPv6 强制令（中国 2021 行动计划、美国 OMB M-21-07）
  在数据里清晰可见**；对照韩国政府站 AAAA 仅 0.5%、印度 10.4%、法国 11.1%。
- **pilot 证据**：印度 top-20 中 18 个政府门户，从日本干净成功率仅 56%。
- **数据**：`results/2026-09-02_jp-conoha_sites_10x10000_cnfixed/country_report.md` §3。

### A3. ✅ 各国头部网站的 IPv6 化差距是数量级的：日俄韩远低于欧美，印度 full 率最高

- **主张**：国家头部站（本国用户真正访问的站）的 IPv6 化不仅低于 Tranco 全球口径，国别差异达数量级。
- **证据（10 国日本轮正式版，2026-09-06；递补 + http 补测 + www 回退后，成功站 99,4xx；分母 = 成功站）**：
  首页 AAAA：**UK 44.8 / IN 40.5 / DE 40.2 / FR 38.3 / US 38.2 / IT 33.5 / CN 31.5 / KR 19.3 / JP 15.0 / RU 6.8**。
  full：**IN 19.1**（最高）/ CN 15.5 / DE 11.3 / FR 11.0 / US 10.5 / KR 9.5 / IT 9.3 / UK 9.1 / **JP 3.4 / RU 2.6**。
  全体 AAAA 30.8% / full 10.1%（Tranco 新队列 46.7 / 15.9）。运营者口径 C-full：UK 40.8 … JP 12.2 / RU 6.3，排序不变。
- **排名分层（§4）**：韩国头部效应最强（top-1000 AAAA 33.0% → 尾部 17.6%）；印度/日本各档接近；
  俄罗斯全档 <8%；德国 top-1000 50.7% 最高。
- **中国双源敏感性（§5）**：CrUX 来源 3,000 站 AAAA 39.2% / full 16.8%，Chinaz 来源 8,000 站 28.4% / 14.9%
  ——Chinaz 尾部拉低 AAAA 但 full 接近；结论方向不变。±186 敏感性：数字到小数点后一位不变。
- **AAAA-but-unreachable 的 geo 信号**：中国 **251** 站（其他国家 7–67）→ 从日本看中国站 IPv6 路径问题，
  待中国本地轮交叉验证（A1）。（口径注记：http 入口站的 IPv6 探测（TLS:443）不适用，已标 n/a_http 且不计入。）
- **入口口径（www.）**：成功站中需 `www.` 入口的比例 **JP 17.7% / CN 19.9%**，欧美 ≤2.8%——
  "apex 不配地址"是东亚站点的结构性习惯；以 eTLD+1 为入口的测量（含原论文 Tranco 口径）会系统性
  低估东亚可达性（C9/C11）。
- **损耗与判定阶梯（§2，占全部站）**：递补后纯失败 全体 6.3%（CN 12.3 / IN 9.3 / JP 9.1 最高；DE 1.7 最低）；
  no_address JP 5.6%（www 回退后仍剩）、server_down CN 7.3% / IN 5.1%（疑 geo/超时，待本地轮）；
  dead_domain 全部 ≤0.5%（CrUX 榜单新鲜）。http 入口补测捞回 1,953 站（失败站的 14.6%），www 回退捞回 3,770 站（34.8%）。
- **数据**：`results/2026-09-02_jp-conoha_sites_10x10000_cnfixed/country_report.md`（`country_report.py`）、
  `summary_by_country.csv`、`data/raw/.../failure_verdicts.csv`。

### A4. ✅ Tranco 名单 22 个月换血 1/3（churn）

- **主张**：2024-10 与 2026-08 的 Tranco top-100k 重叠仅 **67.7%**；
  基于"当年名单"的纵向结论必须处理队列老化。
- **证据**：Z3Z3G vs W36Q9 精确集合对比（`make_tranco_targets.py` 两种模式产物）。
- **推论**：固定队列（答"同批站变了吗"）与新队列（答"当下生态如何"）必须分开测。
  我们两轮都做——原论文只有固定队列一个视角。
- **测量侧证据（两轮同协议对照；http 补测后，2026-09-06）**：新队列 full **15.7%** / AAAA **45.6%**，
  均高于固定队列（14.6%/44.0%）；**新晋站比跌出站更 IPv6 化**（full 22.3% vs 18.6%，
  AAAA 51.9% vs 45.9%）→ 榜单换血本身在推高全网头部的 IPv6 水平。
  注意构成效应仍在：两个流动组的 full 率都高于留存组（13.1%），
  与 A5 的"小站/单主机页富集于 full"一致。
- **数据**：`results/cohort_compare/report.md`（`cohort_compare.py`）。

### A5. ✅ 固定队列四点纵向：IPv6 采用在加速，但名单在老化

- **主张**：同一批 Tranco 100k 站（Z3Z3G）四个时间点，IPv6 采用单调上升且最近 13 个月
  加速；损耗率同步爬升（名单老化）。
- **证据（平衡面板 77,455 站 = 四轮全部成功；http 补测后）**：full 11.5 → 11.9 → 12.3 → **14.6%**；
  首页 AAAA 41.9 → 42.7 → 42.9 → **45.0%**。最近 13 个月 full +2.3pp，超过此前 9 个月
  +0.8pp 的总和；增量几乎全部来自 partial → full（补齐），partial 占比持平。
- **全体口径（分母 = 成功爬取站；http 入口补测后与原论文同协议）**：2026-08 首页 AAAA 44.0% / full 14.6% / partial 29.4%，
  对照他们 2025-07 的 42.4 / 12.6 / 29.8；损耗 16.8 → 17.7 → 18.2 → **18.0%**（入口对齐后损耗几乎持平，老化效应主要体现在 no_address 增量）。
- **流失偏差（判定阶梯拆分后）**：按 2024-11 状态分组的 2026 "站点消失"率（gone = 权威 NXDOMAIN
  或注册但无地址）：v4only 2.3%、partial 2.1%、**full 6.4%**。full 组消失率 3 倍不是
  "IPv6 站先死"，而是**构成效应**：full 组 2026 依赖规模中位数仅 3 个主机（v4only 11、partial 13），
  34% 的 full 站 ≤2 个主机——full 里富集了单主机工具页/跳转桩/基建域，它们最易被下线。
  平衡面板结论不受影响（消失站本就不在面板内），但"full 占比"的解读要带这个构成注记。
- **真实老化 vs 固有污染（http 补测后）**：曾存活后消失（dead_domain/no_address）2,342 站（2.3%），
  其中权威 NXDOMAIN 的自然死亡 1,510 站（1.5%）；失败站中 2/3 在原论文三轮里也从未成功
  （Tranco 的非网站/基建域，见 B2）。入口对齐后名义损耗 18.0% ≈ 原论文 2025-07 的 18.2%，
  老化主要体现为 no_address 增量而非损耗率爬升。
- **数据**：`results/longitudinal/report.md`、`trajectories.csv`（`longitudinal.py`）；
  `data/raw/.../failure_verdicts.csv`。

### A6. 🟡 CrUX 目标集比 Tranco 干净得多

- **主张**：pilot 损耗 10.5% vs 原论文 Tranco 16.8%——CrUX（真实浏览器访问的 origin）
  天然排除了大量非网站域与死域，作为"网站"研究的目标集质量更高。
- **数据**：pilot_report.md；全量日本轮后给出 10 万站级别的对照。

### A7. ✅ "损耗"的解剖：失败 ≠ 死亡，需判定阶梯

- **主张**：浏览器口径的 loading-failure 显著高估不可达——需要死亡判定阶梯
  （权威 DNS NXDOMAIN / 裸 TCP+TLS / 轻量 HTTP）把真死亡与反爬误伤分开。
- **证据（pilot，21 个纯失败站复核）**：dead_domain **0**、browser_only_failure **9**
  （轻量探测有响应，浏览器测不到）、no_address 7（apex 未配地址）、server_down 5。
- **推论**：原论文 16.8% 损耗与我们 Tranco 轮 ~25% 失败中，均混有相当比例的
  "活着但浏览器测不到"；纵向死亡分析只认权威 NXDOMAIN（+跨天+第二 vantage 复核）。
- **证据（Tranco 固定队列；http 入口补测后仍失败的 17,994 站，2026-09-06）**：no_address **11,560**（64%，
  域名仍注册但无 A/AAAA）、server_down 3,398（19%）、dead_domain 1,933（11%，权威 NXDOMAIN）、
  dns_error 619、**browser_only_failure 仅 456（2.5%）**——补测前为 2,860：http 入口补测把
  "活着但浏览器测不到"的站绝大多数捞了回来（多为 http-only），剩余 456 才是真正的反爬/JS 依赖。
  → 名义损耗 18.0% 中真正不可达上限 ≈ 17.5%；仅 1.9% 的域名是 registry 级死亡。
- **证据（新队列 W36Q9；http 入口补测后仍失败的 17,113 站，2026-09-06）**：no_address **12,715**、
  server_down 3,313、**browser_only 492**（补测前 3,044，同样被 http 入口捞回）、**dead_domain 仅 235**
  （0.24%）、dns_error 316。
  → 死亡（NXDOMAIN）确为老化产物（固定队列 1,978 vs 新队列 238）；但 **no_address 与名单
  新旧无关（11,716 vs 12,881）——全新 Tranco 榜单也有 ~13% 域名无地址记录**，
  "DNS 流行度 ≠ 有网站"是 Tranco 的固有属性（B2 的最终量化）。
- **第二 vantage 复核 ✅（合作者，住宅网络 jp-home，2026-09-04，固定队列 6,172 站）**：
  与 jp-conoha 判定一致率 **97.0%**；dead_domain 确认 1,944/1,978（98.3%），server_down 确认
  3,446/3,551（97.0%）；**仅 102 站（1.7%）从住宅网络得到响应**（server_down→browser_only 90、
  dns_error→browser_only 12）= 数据中心 IP 被歧视的实际规模，可忽略但需在论文注明。
  dead_domain→dns_flaky 32 站 = resolver 差异。
- **第二 vantage 复核（续，合作者 2026-09-07）**：新队列 3,864 站一致率 **97.9%**（dead 确认 234/235，
  住宅网络有响应 62 = 1.6%）；**10 国轮 3,912 站一致率 94.7%，住宅网络有响应 183 = 4.7%**，
  按国：Korea 83/586, China 52/864, Russia 15/317, Italy 13/317, India 7/640 → 从日本数据中心判为 server_down 的站里，中国/印度有一部分对住宅 IP 或不同路径可达，
  是 geo/数据中心歧视信号，与 A2/A3 一致；本地轮将给出最终答案。
- **数据**：三轮 `data/raw/*/failure_verdicts.csv` + `failure_verdicts_jp-home.csv`（均已入库）。

### A8. ✅ "full" 是刀锋分类：原论文自身相邻两轮就有 12–15% 的 full 掉级

- **主张**：full 的判定条件（全部资源域名都有 AAAA）对第三方依赖的随机变动极敏感；
  解读 full 占比的小幅变化时必须以此为噪声基线。
- **证据（原论文数据内部，平衡面板）**：full 保持率 2024-11→2025-04（5 个月）81.7%，
  2025-04→2025-07（3 个月）84.6%；三轮内状态完全不变的站仅 **87.7%**。
  我们 2025-07→2026-08（13 个月）full 保持率 61.9%，**换算每月速率与他们内部一致**
  （full→partial 2.3%/月 vs 他们 2.9–3.8%/月；partial→full 1.4 vs 1.3%/月；
  v4only 流出 0.8 vs 0.8%/月）→ 跨爬虫（OpenWPM→Playwright）没有引入额外抖动，
  转移矩阵可以按"真实变化 + 固有抖动"解读。
- **数据**：`results/longitudinal/report.md` §2 四张转移矩阵。

### A9. ✅ 三层口径：4/5 的 partial 是第三方拖的，运营者口径 full 是论文口径的 2.6 倍

- **主张**：full/partial 的答案取决于"算谁的资源"。论文口径（全部资源）回答用户体验；
  运营者口径（仅第一方）回答站点自身基础设施；两者之差 = 第三方生态（广告/追踪/CDN）
  的 IPv6 拖累。应三层并报，而非只报论文口径。
- **证据（新队列 W36Q9，80,039 成功站；`classify.py` 口径，排除重定向跳）**：论文口径 full **15.9%**；
  运营者口径 full **40.2%**；partial 站中 **81.9%第一方资源已全
  IPv6、纯被第三方拖累**。固定队列同口径：A-full 14.8% → C-full 39.2%，
  第三方独拖 81.2% of partial——两个队列一致。
  拖累最多的 IPv4-only 第三方域：ad.doubleclick.net（6,002 站）、
  hagen.challenges.cloudflare.com（5,669）、cm.g.doubleclick.net、www.clarity.ms、
  match.adsrvr.org 等——广告竞价与追踪像素为主；覆盖 80% 依赖关系只需前 778 个域名。
- **第三层（内容口径 B：剔除 ads/tracking）🟡 初值（VT 第 1 天，拖累主机覆盖 ~2/3）**：
  新队列 A-full 15.9% → **B-full ≥ 19.4%**（+2,766 站），另 6,100 站（24.8% of partial）的阻塞者
  仅剩 ads + uncategorized 混合、待分类补全后可能再升 → B 上界约 27%；固定队列同口径
  14.8% → ≥18.2%。**关键洞察**：按拖累站数加权 ads_tracking 占 78.9%，但"只被广告拖累"的
  partial 站仅 11–25%——大多数 partial 站的阻塞者是多源的（广告 + CDN/安全/其他各一两个），
  所以 B 口径远低于 C 口径（41.1%）。
- **"谁拖了后腿"初表（两队列合并，按拖累站数加权）**：ads_tracking 78.9%、uncategorized 11.2%、
  other 3.4%、cdn_hosting 3.0%、security 1.6%（Cloudflare 挑战页）、social 1.0%、analytics 0.3%。
  来源：VT-FQDN 仅 509 主机、VT-eTLD+1 4,072、EasyList 3,834、curated 944、无 5,103
  → **VT 单独覆盖率约 1/3**，原论文若仅用 VT 应有相当比例 uncategorized（引用前核对其原文）。
- **数据**：`classify.py` 新增 `class_dns_fp`/`class_reach_fp` 列与汇总列 `fp_full`/`third_party_only_partial`。

### A10. 🟡 partial 的严重程度：约 2/3 是"功能性"阻塞，安全闸门与 CDN 是主因

- **主张**：原论文的 partial 是扁平的；按"阻塞主机的资源类型 × 服务分类"可分出
  **functional**（script/xhr/fetch/stylesheet/document 类阻塞者且非 ads/analytics → IPv6-only
  客户端下功能会坏）、**decorative**（阻塞者全是广告/统计或仅图片/像素/字体）、
  **unknown**（功能类阻塞者只剩 uncategorized）。
- **证据（两队列一致）**：新队列 partial 24,606 = functional **63.9%** / decorative 19.4% /
  unknown 16.7%；固定队列 64.6 / 19.0 / 16.4。functional partial 占成功站的 **19.6%**。
- **功能性阻塞者的类别**（新队列 15,719 站，站可多类）：security **36.1%**、other 29.3%、
  cdn_hosting 28.3%、first_party 子域 24.7%、social 14.3%。
- **最大单点：Cloudflare 挑战脚本主机 `hagen.challenges.cloudflare.com` 只有 A 记录**
  （8.8.8.8/1.1.1.1 均 NoAnswer；入口 `challenges.cloudflare.com` 与 www/cdnjs 均为双栈）→
  5,669 站的 partial 里有它，且是 `fetch` 类 → Cloudflare 自家 bot 闸门在 IPv6 上缺一块，
  站长无法自行修复。其后：analytics.tiktok.com 1,375、`*.cloudfront.net` 780、
  pixel-config.reddit.com 721、Shopify/Zendesk 基建数百站。
- **注意事项**：VT/EasyList 标签并不完美——analytics.tiktok.com、pixel-config.reddit.com 被标 social
  但实为追踪像素，prebid 主机被标 cdn；论文里 functional 比例应给出"社交/其他类按追踪处理"的
  敏感性下界（把 social 归入 decorative 后 functional 约降 5–8pp）。
- **数据**：`classify.py --dep-categories`（`partial_kind`、`n_blockers_functional` 列，
  汇总列 `partial_functional/decorative/unknown`）。

## B. 原论文的边界（公允表述 = 我们的扩展空间）

### B1. ✅ 只查 AAAA，不测连通

原论文的 full/partial 判定只基于 AAAA 存在性（vantage 美国西部，仅 DNS）。
`class_reach` 口径与 AAAA-but-unreachable 维度（A1）是我们的直接增量。

### B2. ✅ Tranco 头部被基础设施域污染

Tranco 按 DNS 流行度排名，`amazonaws.com`（第 2）、`gstatic.com` 等 CDN/基建域
高居榜首但**没有可访问的首页**：我们复现轮前 40 站失败 16 个（40%）。
这部分"损耗"不是网站不可达，而是目标集里混着非网站；原论文的 16.8% 同样含此成分——
**量化**：我们 2026 失败站里 67.9%（14,104 站 = 全体的 14.1%）在他们三轮中也从未成功，
其中 11,275 站为 dead_domain/no_address，即 Tranco 100k 里约 1/7 从一开始就不是可爬的网站。
（我们的 10 国数据集在构建期做了 INFRA 过滤；复现轮为同口径不过滤。）

### B3. ✅ 单一地区 vantage、单一（全球）名单

论文 §4.1/§4.4：两个 vantage 均在美国西部（一住宅网、一校园网），"observed no significant differences
between our two vantage points"，并承认 "results may vary by location due to variations in CDN and
advertising selection"。无法回答国别问题（A2/A3），也无法区分 geo-block 与真不可达。
双 vantage（日本 × 各国本地）× 分国家 CrUX 名单是我们的设计增量。

### B4. ✅ 固定名单的队列老化未被分离（原文已核对）

论文 §4.4 只提及"top list 的选择、年龄、规模会影响结果"这一通用局限，三轮比较（Fig. 5 "Change" 列）
直接对全体 100k 报变化，未做平衡面板或死亡/老化拆分；损耗从 16.8% 爬到 18.2% 未被讨论。
我们的平衡面板 + 判定阶梯（A5/A7）是直接补充。

### B6. ✅ 论文自认的局限恰是 A9/A10 的切入点（原文 §4.4）

"our treatment of all third-party resources as a single category may overlook differences in functional
importance... a broken ad is less disruptive than a missing JavaScript library"——A10 的功能性/装饰性
partial 正是对此的量化；论文另报告 565/24,384（2.3%）partial 仅因第一方 IPv4-only 资源，
与我们"81.9% 的 partial 第一方已全 IPv6"互为补集视角（A9）；并估计 ~106 站（0.4%）因
Happy Eyeballs 协议相关资源选择而可能误分类。

### B5. ✅ 协议成本使"首页+5内链"难以普及——但口径差可校准

复现表明 +5内链协议成本仅 ×2.5（缓存效应，非纸面 ×6）；且用他们的公开数据可精确
校准两种口径的系统差（见 C2），仅首页协议 + 校准值是合理的低成本替代。

## C. 已确证的方法学校准数字（引用/复用）

| # | 数字 | 出处 |
|---|---|---|
| C1 | 分类逻辑与作者实现逐站等价：三轮 **P=R=100%** | `results/original_paper_validation/report.md` |
| C2 | 论文标题数字 = **2025-07-23 轮 + 成功爬取站为分母**（42.4/12.6/29.8 逐位复现）；依赖口径 = 首页+5内链；仅首页时 full 偏高 **+1.5~2pp**（P≈87%）。**论文原文核对 ✅（§4.2, Fig. 5）**："we label websites loading-failure for pages with DNS or HTTP errors and TLS failures. Resources that face such failure are excluded from our analysis, as these failures are independent of IP version"；"We ignore the 18,178 websites that fail to connect and examine the remaining 81,822"；Fig. 5 表：Loading-Failure (NXDOMAIN) 13,376 + (Others) 4,802，Connection Success 81,822 = 100% 分母。论文自己也报告了仅首页口径：不点 5 内链 full 从 12.5% 升到 14.1%（与 C2 一致） | `data/external/paper/ThottungalValapu25a.pdf` |
| C3 | +5内链实测成本 **×2.5**（0.7 → 0.28 站/s，10 并发） | 50 站基准（2026-08-29） |
| C4 | Z3Z3G ∩ W36Q9 = **67.7%** | A4 |
| C6 | **"首页"必须按落地主机（root_fqdn）判**：按 apex 判首页 AAAA 率 36.7%，按落地主机 44.0%（差 7pp；9% 的站 apex 无 AAAA 但 www. 有；49% 的站落地主机 ≠ apex）。他们 root_fqdn 与我们 final_url 主机 90.7% 一致，其依赖集含 apex 跳的站仅 4.5% → classify.py 已对齐 | Tranco 轮 apex/landing 交叉表（2026-08-30） |
| C7 | 转移每月速率基线：full→partial ~2.3–3.8%/月，partial→full ~1.3–1.4%/月，v4only 流出 ~0.8%/月（原论文内部与跨爬虫一致） | A8 |
| C8 | **跨轮可重复性（3 天间隔，67,709 重叠站）：总一致率 98.8%**，full 保持 96.2%、partial 98.1%、v4only 99.5%、fail 98.9% → A8 的月度转移（full 保持 84.6%/3 个月）主要是真实漂移而非测量噪声 | `results/cohort_compare/report.md` §2 |
| C9 | **原论文爬虫协议台账（作者 2026-09-03 回信 + tmautils-core 源码）**：入口 URL = **`http://{site}`** 跟随重定向（我们 = `https://`）；OpenWPM `BrowseCommand(num_links=5, sleep=3)`，整个序列 timeout 30s，`bot_mitigation=True`，10 浏览器；内链 = 同 **hostname** 随机点击（我们 = 同 eTLD+1 确定性抽样）；非网络错误的失败站每 chunk 重试至多 3 次；DNS 取自浏览器 `dns_instrument`（我们 = 固定 8.8.8.8）。名单 = `tranco` 包 top-100k 默认榜。**http-only 影响量化**：我们判为失败的站里 443 不通但 http:// 有响应的有 1,264（固定队列）/ 1,399（新队列），另 tls_error 525/664 → 约 1.3–1.4% 的站按判定数据估计因入口协议差异被计为失败；**实际 http 补测捞回固定队列 2,772 站（失败站的 13.4%）**，损耗 20.8% → **18.0%**（原论文 2025-07 为 18.2%，入口对齐后损耗率亦对齐），AAAA 44.0 / full 14.6 / partial 29.4；其余差异经 C7/C8 验证不改变结论 | `verify_failures` 交叉表；作者邮件 |
| C10 | 原论文的依赖分类用 **VirusTotal 域名分类**（作者邮件；论文 §4.3 Fig. 9）——**但只对 396 个 span ≥ 100 站的"重击"IPv4-only 域名分类**（ads ≈175、information technology ≈70、trackers/CDN/analytics 各 ≈25），不是全量；我们对全部第三方主机分类是扩展。学术 API 已获批（2026-09-03，20,000/天）。**VT 分类挂在 FQDN 上**：`ad.doubleclick.net` 有标签而 `doubleclick.net`/`google-analytics.com`/`cloudflare.com` 为空 → 必须按 FQDN 查、空则回退 eTLD+1；厂商标签不统一（ads / advertisements / technology）→ `categorize_deps.py` 的 CLASS_RULES 按优先级归一化（泛化标签不投票）。**VT 对广告竞价/追踪像素主机覆盖不足**（top-30 拖累域 20 个无标签：match.adsrvr.org、pixel.rubiconproject.com、px4.ads.linkedin.com…）→ 兜底链 VT 具体类 > CURATED 基建表 > EasyList/EasyPrivacy（2026-09-03 快照）> VT other；`source` 列可分离出 VT-only 口径对齐原论文 | `code/analysis/categorize_deps.py`；`data/external/easylist-20260903/SOURCE.md` |
| C11 | **www. 入口回退（CrUX 数据集）**：apex ERR_NAME_NOT_RESOLVED → 试 `www.`；10 国轮 10,824 失败站中 3,770（34.8%）由此恢复；成功站中 www 入口占比 JP 17.7% / CN 19.9% / KR 2.7% / 欧美 ≤2.8%。Tranco 复现轮不回退（同原论文口径）。**敏感性（隔离目录，http 入口 + www 回退）**：固定队列原论文口径的 17,994 个失败站中 **2,421（13.5%，= 全榜 2.4%）用 `www.` 可打开**，这些站 AAAA 36.3% / full 22.3%（full 率高于全体：多为单主机小站）；新队列 17,113 失败站中 **2,849（16.6%，全榜 2.8%）**可打开，AAAA 34.1% / full 20.6% → 原论文 eTLD+1 入口口径把约 2.4% 可达网站计为 loading failure（两队列一致）。**用他们自己的数据交叉验证**：固定队列 www 恢复的 2,421 站中 2,190（90%）在原论文三轮里也全部失败，2024-11 的 failure_reason 为 `dnsNotFound` 2,144 站——即这些站在原论文中同样被计为 loading failure；作者代码（tmautils-core）入口固定为 `http://{eTLD+1}`，无 www 回退。**对论文标题数字的影响（重算，用我们 2026 分类作这些站的代理）**：2025-07 轮加回 2,273 个 www 可恢复站 → 损耗 18.2% → **15.9%**，AAAA 42.4 → 42.2%，full 12.6 → **12.8%**，partial 29.8 → 29.4%——损耗率被高估 2.3pp，采用率数字仅 ±0.4pp，结论不变 | `results/*_wwwfallback/summary_by_country.csv` |
| C5 | 入口协议注记：apex 无 A 记录的域名（japanpost.jp 等）按原论文口径原样访问计 loading-failure；pilot 中 6/200 | pilot failures.csv |

## 维护约定

- 新证据到达（每轮测量/分析完成）→ 更新对应条目的成熟度与数字 → 随 push 同步；
- 引用原论文行为（"他们做了/没做 X"）前，以论文原文核对，不凭数据推断下断言；
- 数字一律给出处路径，保证 report/sync 时可溯源。
