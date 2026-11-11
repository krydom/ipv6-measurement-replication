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
  IPv6、纯被第三方拖累**。固定队列同口径：A-full 14.6% → C-full 38.5%，
  第三方独拖 81.2% of partial；10 国轮 10.1% → 27.6%、84.4%——三轮一致（2026-09-16 重算）。
  拖累最多的 IPv4-only 第三方域：ad.doubleclick.net（6,002 站）、
  hagen.challenges.cloudflare.com（5,669）、cm.g.doubleclick.net、www.clarity.ms、
  match.adsrvr.org 等——广告竞价与追踪像素为主；覆盖 80% 依赖关系只需前 778 个域名。
- **第三层（内容口径 B：剔除 ads/tracking）✅ 终值（2026-09-16，VT 全覆盖 229,216 主机 + 兜底链）**：
  `classify.py` 新增 `class_dns_content`（下界：uncategorized 阻塞者按内容算）/ `_upper`（上界：也剔除
  uncategorized）。固定队列 A-full 14.6% → **B 18.5%**（上界 21.2%）→ C 38.5%；新队列 15.7 → **19.7**
  （22.7）→ 40.2；10 国轮 10.1 → **12.8**（15.2）→ 27.6。三轮 B/A 都是 **1.26×**，C/A 2.6–2.7×。
  **关键洞察**：按拖累站数加权 ads_tracking 占 78%，但"只被广告拖累"的 partial 站只有 **13%**
  （上界 22–25%）——大多数 partial 站的阻塞者是多源的（广告 + CDN/安全/其他各一两个），所以
  B 口径远低于 C 口径。分国家（10 国轮）：只被广告拖的 partial 印度 23.7% / 中国 22.8% / 韩国 16.0%
  vs 欧美 8–11%；俄/韩/中的阻塞者 uncategorized 占 35/22/23%（本土广告技术栈 VT/EasyList 覆盖差，
  B 下界对这三国偏保守）。
- **"谁拖了后腿"表（三轮合并：两 Tranco 队列 + 10 国轮，229,216 第三方主机，VT 覆盖 94.5% @2026-09-15；
  按拖累站数加权，905,306 主机×站对）**：ads_tracking **78.2%**、uncategorized 7.9%、other 4.8%、
  cdn_hosting 4.0%、security 1.7%（Cloudflare 挑战页、hCaptcha）、social 1.7%、media_fonts 0.7%、analytics 0.6%、
  search_portal 0.4%。判类来源（同口径加权）：EasyList **55.0%**、VT-eTLD+1 21.8%、VT-FQDN 5.3%、
  curated 8.8%、主机名 token 1.3%、无 7.9%
  → **VT 自身只给出 27% 拖累对的具体类别**（cookie-sync / RTB / 像素主机基本无标签），原论文若仅用 VT
  应有相当比例 uncategorized（引用前核对其原文）。分轮表（含 VT-only 口径、重击主机数、top-50 主机）：
  `results/dependencies/report.md`（`dependency_report.py`）。
- **数据**：`classify.py` 新增 `class_dns_fp`/`class_reach_fp` 列与汇总列 `fp_full`/`third_party_only_partial`。

### A10. ✅ partial 的严重程度：约 70% 是"功能性"阻塞，安全闸门与 CDN 是主因

- **主张**：原论文的 partial 是扁平的；按"阻塞主机的资源类型 × 服务分类"可分出
  **functional**（script/xhr/fetch/stylesheet/document 类阻塞者且非 ads/analytics → IPv6-only
  客户端下功能会坏）、**decorative**（阻塞者全是广告/统计或仅图片/像素/字体）、
  **unknown**（功能类阻塞者只剩 uncategorized）。
- **⚠ 2026-11-11（见 A29）**：partial 站里 16–21% 是 Cloudflare 挑战页，全部计入 functional；只看 2xx 页面 functional 为 62–63%。
- **证据（三轮一致；2026-09-16 VT 全覆盖后终值）**：新队列 partial 24,849 = functional **69.9%** /
  decorative 20.7% / unknown 9.3%；固定队列 70.8 / 20.3 / 8.9；10 国轮 68.8 / 20.2 / 11.1。functional
  partial 占成功站的 **21.0%**（固定 20.8%，10 国轮 14.2%）。分类补全把 unknown 从 ~16% 压到 ~9%，
  多数归入 functional（初值 64%）。
- **功能性阻塞者的类别**（新队列 15,719 站，站可多类；VT 第 1 天初值，未随全覆盖重算）：security **36.1%**、other 29.3%、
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

### A11. 🟡 依赖类别的 IPv6 就绪度差一倍：广告/追踪依赖 AAAA 率 40–44%，其余类别 57–93%；本土广告生态各国不同

- **主张**：partial 的根因是广告技术栈——不是"第三方"整体落后。按类别看全部第三方依赖
  （不限 partial 站，主机×站对）的 AAAA 率：ads_tracking **40–44%**，security 57%（Cloudflare
  挑战主机拖累），other 55–59%，social 69–73%，cdn_hosting 79–80%，media/fonts 85–89%，
  analytics 87–93%——三轮一致。依赖层面的 AAAA-but-unreachable ≤0.2%（从日本测）。
- **本土拖累主机**（10 国轮，各国 partial 站阻塞者 top-3）：欧美印一律 ad.doubleclick.net /
  Cloudflare 挑战 / clarity.ms；俄罗斯 = top-fwz1.mail.ru、counter.yadro.ru、vk.com（全球广告栈
  缺席，本土栈 IPv4-only）；日本 #2 = s.yimg.jp（Yahoo! JAPAN）；中国 #1 = hm.baidu.com（百度统计）；
  韩国 #3 = tags.crwdcntrl.net。→ "谁拖后腿"有明显的国别结构，可与用户侧采用率对照。
- **原论文 Fig. 9 对照**：他们 396 个重击域（span ≥100 站）ads ≈44%；我们 534/515/366 个重击主机
  ads 占 **81–84%**。差异来源之一是分类源：只认 VT 标签时我们 73% 阻塞对 uncategorized（C10），
  他们的 VT 结果可能经过人工补标或当年 VT 覆盖不同——引用时说明口径。
- **数据**：`code/analysis/dependency_report.py` → `results/dependencies/report.md`（三张表 + CSV）。

### A12. ✅ 东亚的 IPv6 是「进口」的：韩国有 AAAA 的头部站 87% 在 Cloudflare 上，本土托管 IPv6 率 3%

- **主张**：国家级 IPv6 采用率是两种东西的混合——本土托管商/运营者的原生部署，和把站点前置到
  Cloudflare 等美系 CDN 后"顺带"获得的 IPv6。分开看，各国的图景完全不同；这也解释了为什么
  用户侧 IPv6 很高的日本（APNIC ~50%）网站侧只有 15%。
- **证据（10 国轮，按首页 A 记录是否落在 Cloudflare 公布网段；`results/structure/.../report.md` §1–2）**：

  | 国家 | CF 前置 | CF 站 AAAA | **非 CF 站 AAAA** | AAAA 站中非 CF 占比 | 非 CF 的 IPv6 提供者（/32） |
  |---|---|---|---|---|---|
  | Korea | 19.2% | 87.9% | **3.0%** | 12.7% | — |
  | Japan | 8.7% | 79.8% | **8.8%** | 53.7% | CloudFront 25%、Shopify 6%、Akamai 6% |
  | Russia | 3.2% | 94.1% | **3.9%** | 55.9% | Reg.ru 13%、Timeweb 10%、Masterhost、Selectel |
  | China | 11.5% | 90.6% | **26.3%** | 69.0% | CERNET/CERNET2 9%、中国移动、电信 240e |
  | Germany | 20.1% | 88.5% | 28.0% | 55.8% | Hetzner 10% |
  | France | 26.0% | 88.9% | 20.5% | 39.6% | OVH 8% |
  | Italy | 21.8% | 90.0% | 17.8% | 41.6% | Aruba 8.5% |
  | UK | 33.2% | 88.4% | 23.1% | 34.5% | Shopify 11.5%、Microsoft 4% |
  | India | 25.6% | 92.6% | 22.5% | 41.4% | CloudFront 14%、Hostinger 10% |

  韩国 AAAA 站里 2606:4700::/32（Cloudflare）占 **87.2%**，top-5 前缀覆盖 96%；中国是唯一一个
  本土网络（教育网、三大运营商）贡献 IPv6 的国家（政策驱动）；欧洲本土托管商（Hetzner/OVH/Aruba）
  自己上了 IPv6。Tranco 全球榜：CF 前置 34.8%，AAAA 站 65.9% 在 Cloudflare。
- **Cloudflare 上的「主动关闭」率（2026-09-19 补）**：CF 默认开 IPv6，所以 CF 前置站无 AAAA = 站长在面板里关掉了
  IPv6 Compatibility——这是能测出的唯一「主动抵触」指标：日本 **20.2%**、美国 18.1%、韩国 12.1%、英国 11.6%、
  德国 11.5%、法国 11.1%、意大利 10.0%、中国 9.4%、印度 7.4%、俄罗斯 5.9%。日本最高，与其用户侧 ~50% 的采用率对照
  很刺眼（常见原因：后端日志/WAF/地理判断不支持 IPv6 客户端地址）。
- **含义**：论文里应并报「原生 IPv6 率」（非 CF 站）——它才反映一国托管产业的状态；
  同时，一国网站的 IPv6 依赖单一美国公司是脆弱性。前缀归属经 RDAP 核对（脚本 `PREFIX_OWNERS`）。
- **数据**：`code/analysis/structure_report.py` §1–2 → `results/structure/<run>/cloudflare_by_country.csv`、`prefix_top.csv`。

### A13. ✅ 「full」结构上是小站现象：依赖 >20 个主机的站 full 率 0.3%，>50 个为 0

- **主张**：原论文的 full/partial 二分法在很大程度上测的是**页面复杂度**而不是运营者意愿——
  full 的概率随依赖数指数下降。这是对原论文分类法的方法论批评，也是三层口径（A9）的理论依据。
- **证据（10 国轮 §4；Tranco 新队列同型）**：full 站依赖主机数中位数 **2**，partial 17，ipv4_only 11。
  按依赖数分档的 full 率：1 主机 24.6%（= AAAA 率）、2–5 个 19.1%、6–10 个 10.5%、11–20 个 **4.3%**、
  21–50 个 **0.3%**、51+ **0.0%**——而各档首页 AAAA 率基本平（25–42%）。Tranco：11–20 个 6.9%、
  21–50 个 0.5%、51+ 0.0%。
- **含义**：可建模 P(full | n) ≈ p_home × p_3p^n；国家间 full 率差异一部分只是页面依赖数差异
  （日本 partial 站依赖中位数 27，中国 7）。**首页+5 内链**协议进一步放大：home-full 站被内链拉成
  partial 的比例日本 **23.5%**（依赖数十国最高）、德法意英 15–16%、韩国 6%（§5）。
- **数据**：`results/structure/<run>/deps_vs_class.csv`、`home_vs_links.csv`。

### A14. ✅ 反事实：Cloudflare 一个 A-only 主机名压住了全球榜 5,243 个站——修它一个，full 15.7% → 22.0%

- **⚠ 2026-11-11 更正（见 A29）**：下面第一步升 full 的站 98.5% 是 Cloudflare 给爬虫的挑战页（主文档 403），不是站点自己的页面；
  只看 2xx 页面时最好的单个主机只加 0.3–0.4 点。数字保留，「一条 DNS 记录 +6 点」的读法不成立。
- **主张**：把"谁拖后腿"做成可操作的排序：对每个 partial 站取阻塞集合（无 AAAA 的主机，含第一方
  子域），贪心地逐个"修复"能让最多站立刻升 full 的主机。结果极度头部集中。
- **证据（§10）**：Tranco 新队列修复 `hagen.challenges.cloudflare.com` 一个主机 → **5,243 站升 full**
  （full 15.7% → **22.0%**，相对 +40%）；再加 ad.doubleclick.net 只多 296 站；修 100 个主机累计 25.0%。
  10 国轮：修 1 个 → 10.1% → 13.4%；英国 9.1% → **17.4%**、法国 11.0 → 15.9、德国 11.3 → 15.4、
  美国 10.5 → 14.9；中国第 2 个是 hm.baidu.com、俄罗斯是 counter.yadro.ru / top-fwz1.mail.ru。
  partial 站里 **30–35% 只有 1 个阻塞者**（中位数 3–4 个），所以单点修复效果大；剩下 40% 有 ≥6 个
  阻塞者，怎么修都升不了。
- **含义**：Cloudflare 自家 bot 闸门的 IPv6 缺口是当前全球网站 IPv6-full 率的最大单一瓶颈，
  站长无法自行修复（A10 已指出主机本身只有 A 记录，入口 challenges.cloudflare.com 双栈）。
  可作为论文的"actionable finding"并通知 Cloudflare。
- **组织级（2026-09-19 补）**：把阻塞主机按公司归并后再贪心——Tranco：Cloudflare 一家 → 22.0%，+Google 22.5%，
  +Microsoft 22.9%，+Amazon 23.2%，15 家 24.4%；10 国轮：Cloudflare 13.4% → 四家（+Google/Microsoft/Amazon）14.3%。
  各国前三家几乎一律 Cloudflare / Google / Amazon|Microsoft，例外：中国 Baidu 第一、俄罗斯 yadro.ru / VK。
  → **四家美国公司的决定 = 全球网站 IPv6-full 率能否从 16% 到 23%**。
- **数据**：`results/structure/<run>/counterfactual_greedy.csv`（主机级）、`counterfactual_org.csv`（组织级）。

### A15. ✅ 公共部门是各国 IPv6 的领头者或落后者，取决于有无强制令（结构化二级域，零成本分类）

- **主张**：日韩中英印的域名注册体系本身编码组织类型（co/or/ac/go…），按此分组比 flags 更细。
- **证据（§6）**：中国 gov.cn AAAA **67.4%** / A-full 41.8%、edu.cn 51.8% / 38.2%（2017 行动计划 + 2021
  部署通知，政府/教育先行）；日本 go.jp 31.2% 是日本最高类别（co.jp 14.9%）；英国 gov.uk 23.2%、
  nhs.uk **14.4%** 低于 co.uk 48.4%；印度 gov.in **10.4%**（NIC 托管）低于扁平域 45.8%；韩国 go.kr
  **0.5%**、ac.kr 0.6%、or.kr 1.9%、co.kr 7.3%——韩国的 31.7% 几乎全部来自 .com 类扁平域名
  （= Cloudflare，见 A12）。
- **含义**：与政策文献对照（美 OMB M-21-07、中 2017/2021、印 DoT 2010 路线图、韩日无网站侧强制）；
  美国政府站 56.1% AAAA 可用 NIST USGv6 监测做外部校验。
- **数据**：`results/structure/<run>/org_type_by_sld.csv`。

### A16. 🟡 本土第三方生态决定各国 partial 的"国籍"：hm.baidu.com 无 AAAA 拖住 27% 的中国站

- **证据（§9）**：Google Tag Manager 嵌入率日本 78%、美英 60%、韩国 54%、德国 40%，全部双栈；
  中国 top-1 是 hm.baidu.com（26.9%，**无 AAAA**），俄罗斯 mc.yandex.ru 70.8%（有 AAAA）但 top-fwz1.mail.ru
  28.7%（无）。第三方 TLD：俄罗斯 .ru 35.6% 与 .com 持平，其余国家 .com 54–70%、本土 ccTLD ≤15%。
  集中度：印度 35 个主机覆盖 50% 依赖对，中国要 203 个、覆盖 80% 要 2,915 个（碎片化）。
- **注意**：从日本测得的 www.google.co.jp 是 vantage 产物（Google 按出口地重定向）；本地轮会变。
- **数据**：`results/structure/<run>/third_party_top.csv`、`third_party_concentration.csv`。

### A17. ✅ 中国 AAAA 不可达集中在中国移动：2409:8c6a::/32 上 52 站 33 站从日本连不通

- **证据（§3）**：中国 251 个 AAAA-but-unreachable 站按 /32：中国移动 33/52（63%）、电信 240e 各段
  约 50–85%、CERNET 19/149（13%）、CERNET2 14/130（11%）；IPv4 侧 117.187.0.0/16（移动）27 站。
  其他国家：俄罗斯 Timeweb **25/69**、Reg.ru 9/87；德国 Hetzner 14/413；Tranco 全球 Hetzner 23/331。
- **含义**：不可达不是随机的，是特定运营商/托管商的 IPv6 路径问题（从日本视角）；本地轮的对照
  能区分"路由不通"与"服务未开"。
- **数据**：`results/structure/<run>/unreachable_by_prefix.csv`。

### A18. ✅ 「成功」加载中的软失败：中国 39% 的成功站主文档非 2xx，美英 20% 为 4xx（云 VPS 被 bot 防护拦）

- **证据（§7）**：主文档状态码——中国 4xx 16.9% + 5xx 2.6% + 无状态码 19.4%；美国 4xx 21.1%、英国 20.1%；
  德日印俄 9–12%。Tranco 全球 4xx 20.5%。http-only 入口：中国 8.1%，其余 ≤2.5%。
- **含义**：这些站计入分母，其依赖集合是错误页/挑战页的依赖（往往更少 → 偏向 full）。论文需报告
  按 2xx 过滤的敏感性；也是"云上爬 vs 住宅网爬"偏差（Zeber WWW'20、Jueckstock WWW'21）的证据，
  与合作者住宅复核（4.7% 站仅住宅可达）合成一节。
- **数据**：`results/structure/<run>/soft_failures.csv`。

### A19. 🟡 DNS 运营习惯：美英 13% 的站 www 有 AAAA 而 apex 无；韩国 5.8% 的站重定向到 .com

- **证据（§8）**：apex 无 AAAA 但落地主机有：美国 13.0%、英国 13.1%、中国 11.5%、德法意 7–8%、
  俄罗斯 0.3%——apex 不能 CNAME 到 CDN 的老问题（HTTPS/SVCB 记录要解决的，Zirngibl IMC'23）。
  跨 eTLD+1 重定向：韩国 5.8%（335 站落到 .com，AAAA 61% vs 同域 17%）、美国 5.5%、Tranco 9.4%。
- **数据**：`results/structure/<run>/redirects_apex.csv`。

### A20. ✅ apex 陷阱：11% 的「IPv6-full」站，IPv6-only 用户敲裸域名到不了（美国 22%、英国 19%）

- **主张**：原论文（及我们的主口径）按落地主机（多为 www.）判 AAAA；但用户在地址栏敲的是 `example.com`。
  apex 有 A 无 AAAA 时，IPv6-only 客户端连第一跳（apex → www 的 301）都拿不到。这是「apex 不能 CNAME 到 CDN」
  的老问题在 IPv6 上的后果（HTTPS/SVCB 记录要解决的，Zirngibl et al. IMC 2023）。
- **证据（10 国轮 §11，区分「apex 有 A 无 AAAA」= IPv6 特有陷阱 与「apex 完全无地址」= www-only 站）**：
  full 站 apex 有 A 无 AAAA **11.3%**（美国 21.9%、英国 18.8%、法国 14.1%、日本 11.6%、俄罗斯 2.7%）；
  partial 站 **24.9%**（美国 37.1%、英国 30.9%）。apex 完全无地址（www-only）：日本 full 17.9% / 中国 30.4%，
  其余 ≤2.8%——日中的 www-only 习惯是另一回事。
- **实测验证 ✅（A23，2026-09-22）**：IPv6-only 客户端下，apex 无 AAAA 的 full/partial 站只有 **19.7%** 能打开
  （能开的是 apex 完全无地址、触发 www 回退的 www-only 站），apex 有 AAAA 的 98.0%；双栈 full 站整体 **13%**
  在 IPv6-only 下打不开（175/1,459 为 ADDRESS_UNREACHABLE）。
- **数据**：`results/structure/<run>/apex_trap.csv`。

### A21. ✅ 平台化：IPv6 不是站长决定的，是十来家建站平台决定的；平台站 full 率 0.8%

- **主张**：按资源 URL 指纹识别建站平台/SaaS（Shopify、Wix、Webflow、HubSpot、Cafe24、Bitrix、Tilda…），
  平台站的 AAAA 由平台一刀切；而且平台自己的基建/统计主机没有 AAAA → 平台站几乎不可能 full。
- **证据（10 国轮 §12；指纹覆盖 10.7% 的站，是下界）**：平台 AAAA 率——Webflow 72.6%、Shopify 50.3%、
  HubSpot 45.9%、WordPress.com 34.2%、Wix 6.4%、Squarespace 5.7%、**Cafe24 1.0%**、Bitrix 4.3%、Tilda 2.4%。
  Cafe24 一家托管韩国 **10.8%** 的头部站（AAAA 1.0%）；Bitrix + Tilda 占俄罗斯 11.4%（≤4%）——两国的低采用率
  有一部分就是两三家公司的决定。平台站 full **0.8%** vs 非平台站 11.3%（Shopify partial 49.5%：
  `monorail-edge.shopifysvc.com` 无 AAAA）——站长既开不了 AAAA，也修不了 partial。
- **含义**：网站侧 IPv6 的"决策单位"已从站长转移到平台（与 A12 的 Cloudflare、A14 的四家公司同一叙事）。
- **数据**：`results/structure/<run>/platforms_by_country.csv`、`platforms.csv`（`PLATFORM_SIGS`）。

### A22. ✅ 三层就绪度：Web / DNS 链 / 邮件——韩国 60% 的头部域名 IPv6-only 解析器解析不到；邮件比网页更 IPv6

- **主张**：「代理式 IPv6」只覆盖 HTTP 层。同一域名的权威 DNS 与 MX 往往还是 IPv4-only——IPv6-only
  客户端即使有 AAAA 也可能解析不到（Streibelt et al., PAM 2023）。
- **证据（`dns_chain.py` 2026-09-19，10 国轮 301,079 主机 + 99,314 注册域 MX；zone 就绪 = ≥1 台 NS 有 AAAA；
  未查 glue → 上界；`results/dns_readiness/.../report.md`）**：

  | 国家 | 首页 AAAA | AAAA 站中 DNS 链不可解析 | **apex 域名不可解析（全体站）** | full 站依赖含不可解析 | 有 MX | **MX 有 AAAA** |
  |---|---|---|---|---|---|---|
  | Korea | 19.3% | 1.8% | **59.5%** | 2.3% | 56.3% | 25.0% |
  | Russia | 6.8% | 14.4% | 42.6% | 14.8% | 85.4% | 38.9% |
  | Japan | 15.0% | 9.2% | 32.0% | 11.0% | 83.2% | 34.5% |
  | China | 31.5% | 13.8% | 12.5% | 17.4% | 60.9% | 13.0% |
  | USA | 38.2% | 8.0% | 15.1% | 8.5% | 91.4% | 61.7% |
  | UK | 44.8% | 4.6% | 13.8% | 4.4% | 91.7% | 61.8% |
  | ALL | 30.8% | 6.1% | 24.6% | 7.2% | 81.8% | 45.0% |

  三个要点：① **一国的 DNS 基础设施本身可以是 IPv4-only**：韩国 Naver/Daum/Kakao/Gabia/Cafe24/NCloud 的权威 NS
  全无 AAAA → 韩国 60% 的头部域名（含 go.kr）在 IPv6-only 解析器下根本解析不到；俄罗斯 nic.ru/MTS/Beget 43%；
  日本 Sakura（dns.ne.jp）、Yahoo! JAPAN 32%。② 有 AAAA 的站里 6.1%（俄 14.4%、中 13.8%）"有 IPv6 地址但
  IPv6-only 解析不到"——比 AAAA-but-unreachable（0.5%）大一个量级；full 站里 7.2% 的依赖有此问题
  （最大依赖阻塞 zone：**ax-msedge.net（Microsoft）** 16.8k 对、criteo.com 14.8k、naver.com、adnxs.com、twitter.com）。
  首页阻塞 zone 第一名是 Imperva WAF（impervadns/incapdns，458 站）。③ **邮件比网页更 IPv6**：MX 有 AAAA 45.0% >
  首页 AAAA 30.8%（美英 62%）——因为邮件外包给了 Google/Microsoft；例外中国 13.0%、韩国 25.0%（本土邮件服务）。
  → "代理式 IPv6" 的另一面：凡是外包给美系平台的层（Web 前置、邮件）IPv6 就高，本土自营的层（权威 DNS）就低。
- **数据**：`data/processed/dns_chain_10x10000{,_mx,_blocking_ns}.csv`（98MB，本机 + Drive `processed-large/`）；
  `results/dns_readiness/<run>/{site_dns_readiness,three_layer_by_country,blocking_zones}.csv`。

### A23. ✅ IPv6-only 客户端实验：partial 站 99% 有资源实际加载失败、93% 是功能性资源，但可见内容几乎不受影响；13% 的「full」站根本打不开

- **设计**：6,000 站样本（每国 500 个 AAAA 站 + 100 个 IPv4-only 对照），同一 VPS 背靠背两轮：双栈 →
  进程级 IPv4 REJECT（`scripts/setup_ipv6only.sh`，`measure.py --ipv6-only`）。记录每个资源的实际加载
  错误（`load_error`）与可见文本量（`page_text_len`）。
- **结果（2026-09-19/20 两轮，双栈成功站 5,850；`results/ipv6only/.../report.md`）**：
  - **阻断验证**：IPv4-only 对照组 IPv6-only 下加载成功 **3.6%**（37 站，均为两轮间 DNS 变化或 www 回退落到有 AAAA 的主机）。
  - **主文档**：双栈 full 站 **87.0%** 能开，partial 76.7%——失败几乎全是 ADDRESS_UNREACHABLE = apex 陷阱（A20）：
    apex 有 AAAA 的站 98.0% 能开，apex 无 AAAA 的 19.7%。→ 论文口径的 "IPv6-full" 里有 13% 对 IPv6-only 用户是打不开的。
  - **partial 到底坏不坏**：能打开的 partial 站 **98.6%** 至少一个资源实际加载失败（ERR_ADDRESS_UNREACHABLE），
    **93.4%** 失败的是功能性资源（script/css/xhr/document）；但页面可见文本量（`innerText` 长度）中位比值 1.00，
    低于双栈一半的只有 **2.2%**（俄 4.0%、印 3.8%）。→ partial 的损失主要在广告/追踪/挑战脚本层，**正文渲染基本不受
    影响**；A10 的 functional 判定在"资源会失败"意义上准确（functional 组 99.5% 有功能性失败；decorative 组也有 68.6%，
    因分类表把部分追踪脚本归到 other/social），在"页面可用性"意义上偏严——需要更细的可用性指标（交互/JS 错误）。
  - **预测力**：IPv6-only 下实际失败的主机 **89.9%** 是双栈轮预测的阻塞者（无 AAAA）；反向覆盖率只有 39.7%，
    因为一个阻塞者失败后其下游主机根本不会被请求（级联）——DNS 口径高估了"会失败的主机数"，但没高估"会失败的站"。
  - **实际失败最多的主机**：ad.doubleclick.net 548、hagen.challenges.cloudflare.com 489、www.clarity.ms 310、
    googleadservices 192、analytics.tiktok.com 144、klaviyo、trustpilot、monorail-edge.shopifysvc.com、s.yimg.jp——
    与 A14 反事实排序一致。
  - 分国家（AAAA 站 IPv6-only 可开率）：韩国 90.0%、俄 87.5%、印 84.9%、中 83.1% > 日 79.0% > 英 73.8%、**美 64.8%**
    ——美国 apex 陷阱最重（A20：full 站 21.9% apex 有 A 无 AAAA）。
- **方法注记**：两轮相隔 ~5h（同 VPS，先双栈后 IPv6-only）；IPv6-only 轮 0.84 站/s（失败快）。measure.py 的
  requestfailed 钩子曾把纯失败站写进 resources.csv（已修：主文档无任何响应 → 只写失败行；两轮已清洗，
  备份 `resources.prefix.csv.bak`）。样本 `data/processed/sites_v6only_sample_6000.csv`；原始数据归档 Drive。
- **数据**：`results/ipv6only/<run>/{site_ipv6only,groups}.csv`；`results/2026-09-19_jp-conoha_v6only-sample_dualstack/`。

### A24. ✅ 供需缺口：用户侧 IPv6 普及解释不了网站侧的国别差异——日本供需比最低（0.27），意大利/韩国网站侧反超用户侧

- **主张**：接入侧普及（用户 IPv6 占比）与内容侧部署（头部网站 AAAA 率）在十国间只有中等秩相关，且方向不一：
  用户侧高的国家网站侧可以很低（日本），用户侧低的国家网站侧可以更高（意大利、韩国——头部站挂在全球 CDN 上，
  IPv6 是"进口"的，对照 A12）。"用户多了内容就会跟上"在国别横截面上不成立。
- **证据（10 国日本轮 × 三个用户侧公开来源，`code/analysis/supply_demand.py`，2026-09-21；用户侧 = APNIC Labs 30 日平滑
  IPv6-capable（取日本轮定稿日 2026-09-06）/ Google Native IPv6（2026-09-18）/ Cloudflare Radar 人类流量请求占比
  （28 天至 2026-09-21）三源**中位数**；网站侧 = 首页有 AAAA 的成功站占比 = 论文口径 full+partial）**：

  | 国家 | 用户侧（中位数） | 网站 AAAA | 网站 full | 缺口 pp | 供/需 |
  |---|---:|---:|---:|---:|---:|
  | France | 84.5 | 38.3 | 11.0 | **+46.2** | 0.45 |
  | Germany | 71.8 | 40.2 | 11.3 | +31.6 | 0.56 |
  | India | 71.0 | 40.5 | 19.1 | +30.6 | 0.57 |
  | Japan | 56.4 | 15.0 | 3.4 | +41.4 | **0.27** |
  | USA | 55.5 | 38.2 | 10.5 | +17.4 | 0.69 |
  | UK | 52.4 | 44.8 | 9.1 | +7.6 | 0.86 |
  | China† | 35.4 | 31.5 | 15.5 | +4.0 | 0.89 |
  | Italy | 17.9 | 33.5 | 9.3 | **−15.6** | **1.87** |
  | Korea | 17.5 | 19.3 | 9.5 | −1.8 | 1.10 |
  | Russia† | 7.4 | 6.8 | 2.6 | +0.6 | 0.92 |

  ① **相关弱**：用户侧 × 网站 AAAA 的 Spearman ρ = 0.60（n = 10）、剔除†两国后 0.36；× full 率 0.53 / 0.57。
  ② **缺口**：法国绝对缺口最大（84 → 38，46pp），日本供需比最低（用户 56% 只换来网站 15%）；德/印约 31pp。
  ③ **反超**：意大利网站 33.5% > 用户 17.9%（供需比 1.87）、韩国 19.3% > 17.5%——两国头部站的 IPv6 由 Cloudflare 等
  全球 CDN 提供，不依赖本国接入网（A12：韩国 AAAA 站 87% 在 CF）。④ **两个"整齐"的国家**：英国（缺口 8pp）与中国（4pp）——
  英国靠 CDN，中国靠政策同时推两侧（A15 gov.cn 67%）。
- **来源失真（†，取中位数规避，原值保留在表中）**：APNIC 俄罗斯日样本约 2k（其余国家 0.4–5M；Google Ads 2022 年起不在俄投放）；
  Google 分国家统计中国 7.9% / 俄罗斯 79.6% 为服务可达性伪影。Radar 按请求计且只覆盖 CF 客户流量，各国系统性低于 APNIC 5–17pp。
  n = 10 的相关系数只作描述，不做显著性推断。
- **数据**：`results/supply_demand/<run>/{supply_demand.csv,report.md}`；用户侧 `data/external/user-side-ipv6-20260921/`
  （`SOURCE.md`，抓取 `code/analysis/fetch_user_side_ipv6.py`）；图 `figures/supply_demand_<run>.{pdf,png}`
  （(a) 哑铃：每国用户侧 vs 网站侧，灰带 = 三源极差；(b) 散点 + y = x）。

### A25. ✅ 谁在提供各国的 IPv6（origin ASN 视角）：十国 65% 的 AAAA 首页由 Cloudflare 发布；本土 AS 上的站 AAAA 率 11%（韩国 0%、日本 2.3%）vs 外来 AS 47%——缺口在各国的本土大托管商

- **主张**：把 A12 的 Cloudflare 判定推广到全部托管商后，"代理式 IPv6"是十国的普遍结构：IPv6 由少数美系 CDN/云发布，
  各国本土托管商基本没开。"网站侧 IPv6 率"实际上是"本国头部站点有多少挂在 Cloudflare/Akamai 上"的函数；
  真正的缺口在每个国家托管站最多的本土商家（Xserver、KT、Beget、OVH、NIC…）以及 Amazon。
- **方法（`code/analysis/asn_report.py`，2026-09-21）**：RouteViews route-views2/route-views6 RIB **2026-09-04**（10 国轮窗口中点）→ pyasn 最长前缀匹配
  origin AS；AS 名称与注册国来自 `autnums.html`。每站取首页主机第一个 A / AAAA；"本土" = AS 注册国 = 站点国；Cloudflare 单列（含美国站）；
  分母 = 成功站 98,767。数据 `data/external/routeviews-20260904/`（SOURCE.md）。
- **证据 1：AAAA 首页落在谁的 AS 上（`results/asn/<run>/summary_by_country.csv`）**

  | 国家 | AAAA 站 | 本土 AS | **Cloudflare** | 其他全球 CDN·云 | 其他外来 | HHI | **本土 AS 上的站 AAAA 率** | **外来 AS 上的站 AAAA 率** | IPv4-only 站在本土 AS |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | Korea | 1,913 | 0.0 | **88.1** | 8.7 | 3.2 | 7783 | **0.0** | 40.4 | 64.9 |
  | UK | 4,482 | 1.1 | 79.3 | 17.1 | 2.6 | 6239 | 6.5 | 48.9 | 16.4 |
  | USA | 3,810 | 20.3 | 72.4 | 6.7 | 0.5 | 5001 | 15.8 | 64.3 | 73.4 |
  | France | 3,826 | 11.7 | 71.3 | 11.5 | 5.5 | 5132 | 10.9 | 57.6 | 59.7 |
  | Italy | 3,351 | 10.4 | 70.3 | 12.9 | 6.4 | 5033 | 11.5 | 43.1 | 40.4 |
  | India | 4,029 | 0.9 | 65.9 | 22.3 | 10.9 | 4653 | 2.3 | 47.8 | 26.5 |
  | Germany | 4,019 | 26.3 | 54.1 | 14.9 | 4.8 | 3094 | 22.4 | 56.1 | 61.3 |
  | Japan | 1,489 | 6.5 | 53.6 | 38.5 | 1.3 | 3561 | **2.3** | 24.5 | 49.0 |
  | Russia | 682 | 44.1 | 45.9 | 1.2 | 8.8 | 2314 | 3.8 | 20.6 | 84.5 |
  | China | 3,036 | **56.0** | 31.3 | 5.3 | 7.4 | 1241 | 27.5 | 46.2 | 73.3 |
  | ALL | 30,637 | 15.7 | **65.2** | 14.0 | 5.1 | 4254 | **11.2** | **46.6** | 56.7 |

  ① **Cloudflare 一家发布了十国 65% 的 AAAA 首页**：韩国 88%、英国 79%、美法意印 66–72%；只有中国（31%，政策驱动的本土 IPv6）和俄罗斯
  （46%，CF 在俄仅托管 3.5% 的站）低于一半。AAAA 站 origin AS 的 HHI 韩国 7,783、英国 6,239 = 准垄断；中国 1,241 最分散。
  ② **同一国家里，站挂在本土 AS 还是外来 AS，AAAA 率差 4 倍**（11.2% vs 46.6%）。韩国本土 AS 上 5,900 站 AAAA 率 **0.0%**
  （KT 2,163 站 0%、SK 747 站 0%、LG 523 站 0.2%、NAVER 438 站 0%）；日本 2.3%（Xserver 693 站 **0%**、Sakura 1.9–4.0%、IIJ 4.4%、
  NTT Docomo Business 0%）；印度 2.3%（NIC 政府托管 284 站 1.8%）；俄罗斯 3.8%（DDoS-Guard 852 站 0.1%、Beget 595 站 0%、Timeweb 12%）。
  欧洲本土商好一些：Hetzner 30%、IONOS 43%、Aruba 28%、OVH 14%。中国本土 27.5%，但**运营商高、云低**：ChinaNet 52%、Unicom 44%、
  CERNET 71% vs Alibaba 7.5%、Tencent 6.8%（政策先到了运营商，没到云）。
  ③ **Amazon 是多数国家最大的 IPv4-only 托管者**：AS16509 托管日本 **32.9%** 的头部站（3,258 站，AAAA 12%）、印度 22%（28%）、韩国 16%（6.5%）、
  英国 15%（20%）、美国 13.5%（22.5%）——AWS 默认不给 AAAA（CloudFront/ALB 需显式开 dualstack），与 Cloudflare 的 72–88% 形成对照。
  ④ **IPv4-only 站住在哪**：俄 84.5%、中 73%、美 73%、韩 65%、德 61%、法 60% 在本土 AS 上；英 16%、印 27% 在外来云上（主要是 Amazon）。
  → 修复路径按国家不同：东亚/俄 = 本土前三大托管商开 AAAA；英印 = AWS 默认开 AAAA。
  ⑤ **依赖侧（`blockers_by_asn.csv`，按"是该 partial 站阻塞者之一"的 partial 站占比）**：除中俄外，各国 partial 站的阻塞者都以 Amazon 为首
  （日本 **70%**、美国 67%、英国 58%、印度 54%、德法意 50–53%），其后是 Google / Cloudflare / Fastly / Microsoft；本土平台居次——
  日本 Yahoo! JAPAN 37% / LY 36%。中国第一是**中国移动 32%**（hm.baidu.com 等），俄罗斯是 **VK 两个 AS 35% + 21%**。
  韩国 partial 站的阻塞者是 Cloudflare 46% / Amazon 41% / Google 30%；NAVER Cloud、Kakao 涉及全部站的 34% / 25%，
  但它们拖住的多是本就 IPv4-only 的本土托管站。
  ⑥ 观察：Cloudflare 第二 ASN **AS209242** 上的站 AAAA 率只有 31–46%（美 829 站 32.7%、英 31%、印 46%），远低于 AS13335 的 72–88%——
  疑似对应某类产品/套餐或主动关闭（A12 的 opt-out 指标），待核。
- **证据 2：Tranco 两队列（全球榜，同一脚本，`results/asn/2026-08-{28,31}_jp-conoha_tranco100k-*/`）**——全球榜与十国榜结构一致：

  | 队列 | 成功站 | AAAA 站 | Cloudflare | 其他全球 CDN·云 | 其他 | HHI | 美国注册 AS 占 AAAA 站 / 占全部站 | CF 托管全部站的份额（其 AAAA 率） | Amazon 托管份额（AAAA 率） |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
  | 固定队列（2024-10 榜） | 79,234 | 35,513 | **69.7** | 21.1 | 9.2 | 4848 | 85.4 / 71.0 | 35.0%（86.1%） | 13.8%（23.4%） |
  | 新队列（2026-08 榜） | 80,039 | 37,363 | **71.2** | 18.8 | 10.0 | 5066 | 85.5 / 70.3 | 37.1%（86.9%） | 13.1%（23.9%） |

  ⑦ 全球 top-100k 有 AAAA 的首页 **85% 由美国注册的 AS 发布**（全部站按 IPv4 AS 计只有 71%）；十国榜为 78% vs 51%，日本注册 AS 只发布了
  十国榜 0.3% 的 AAAA 首页（却托管 4.4% 的站）、俄罗斯 1.0% vs 8.3%。⑧ 22 个月换血后 Cloudflare 的份额还在涨：托管全部站 35.0 → 37.1%，
  发布 AAAA 站 69.7 → 71.2%——A4 "新晋站更 IPv6 化"的机制就是新晋站更多挂在 CF 上。⑨ 全球榜 partial 站的阻塞者：Cloudflare 涉及 **53%**
  （即 A14 的 challenges 主机）、Amazon 52%、Google 38%、Fastly 28%、Microsoft 26%。⑩ Cloudflare 第二 ASN AS209242 在全球榜托管 2.3–2.9% 的站，
  AAAA 率同样只有 39%（vs AS13335 86%），跨队列稳定，支持 ⑥ 的"产品/套餐差异"假设。
- **口径注记**：origin AS ≠ 托管商法人（转售、代管）；AS 注册国 ≠ 所有者国籍（Akamai 注册 NL、Hostinger CY、NAVER 云 SG 实体托管 438 韩站、
  Meteverse CA = 阿里海外实体托管 227 中站，均按"外来"计——对韩国结论无影响，因这些 AS 的 AAAA 率同样为 0）。RIB 为单日快照，
  路由日内漂移可忽略；`ASNone`（未路由）中国 167 站、俄 5 站。
- **数据**：`results/asn/<run>/{summary_by_country,ipv6_providers,hosters_ipv6_rate,blockers_by_asn,site_asn}.csv` + `report.md`；
  图 `figures/asn_providers_<run>.{pdf,png}`（(a) 各国 AAAA 首页按提供者类型构成；(b) 本土 vs 外来 AS 上的站的 AAAA 率）。
  Tranco 两队列同一脚本已跑（证据 2）；`as_country.csv` = AAAA 首页按 AS 注册国。

### A26. ✅ 站点有没有 AAAA，托管方比国家更能解释（5 倍）；十国差异的 70% 是「托管构成」

- **主张**：国别差异的主要来源不是各国站长的行为，而是各国站点托管在谁的网络上，以及那个网络的默认值。
- **证据（`insights_report.py` §1–2，10 国轮 98,767 个有 IPv4 origin AS 的成功站；托管四分组 = Cloudflare / 美系云与 CDN（Amazon、Google、Microsoft、
  Akamai、Fastly）/ 本土网络 / 其他外来网络，各国同一口径）**：站点级「首页有无 AAAA」的方差，国家解释 **6.9%**，托管分组 **36.7%**，origin AS 45.5%；
  在托管分组之上加国家只多 2.2 点。各组 AAAA 率在十国间的范围：Cloudflare 68–88%、美系云 9–37%、本土 0–28%、其他外来 4–23%。
  Kitagawa 分解（各国 AAAA 率与十国合并值 31.0% 之差 = 构成效应 + 就绪度效应）：十国之间构成效应占方差 **70%**、就绪度 30%。
  英 +13.8 = +15.8 / −2.1；美 +7.1 = +11.9 / −4.8；印 +9.4 = +7.8 / +1.7（靠 Cloudflare）；德 +9.2 = +0.6 / +8.6、中 +2.7 = −10.8 / +13.5（靠本土网络）；
  俄 −24.2 = −18.2 / −6.0（没有 CDN）；日 −16.0 = −8.1 / −7.9、韩 −11.7 = −5.2 / −6.5（两头都亏）。日本站：Cloudflare 上 72%、Amazon AS16509 上 12%、本土网络 2%。
- **含义**：同一批站长在不同默认值下结果完全不同 → 采用的「单位」是中介而不是站点；与原论文在云服务级别的结论（默认开的服务采用率高）一致，这里推到国家层面并量化。
  注意是核算分解不是因果估计（在意 IPv6 的站长可能主动选了有 IPv6 的托管方）。
- **数据**：`results/insights/<run>/{variance_explained,group_by_country,provider_by_country,kitagawa}.csv`；图 `figures/paper_hosting.{pdf,png}`。

### A27. ✅ IPv6 不是棘轮：固定队列 13 个月里 4,541 站新开、2,804 站关掉；新开的 69% 在 Cloudflare

- **证据（`insights_report.py` §5；Tranco 固定队列 2025-07 与 2026-08 都成功且 2026 有 IPv4 origin AS 的 76,681 站）**：新获得首页 AAAA 4,541 站，
  2026 年 **68.8%** 在 Cloudflare（一直有 AAAA 的站 70.1%）；失去 AAAA 2,804 站，12.5% 在 Cloudflare、24.7% 在 Amazon（一直 IPv4-only 的站 12.3% / 22.3%）。净增 1,737。
- **含义**：新开 IPv6 的站长得和老 IPv6 站一样，关掉的长得和 IPv4-only 站一样 → 增长是「加入 / 离开默认开 IPv6 的网络」，不是站长在原有基础设施上开 IPv6。
  只有 2026 年的托管方数据，不能区分「迁移」和「原地开关」；候选 #14（纵向归因）仍需原论文数据。
- **数据**：`results/insights/<run>/fixed_cohort_flows.csv`。

### A28. ✅ 最弱环模型：2xx 页面上 P(full) = q^(n−1)，q = 0.866；页面复杂度解释各国「AAAA 站中 full 占比」r = 0.80

- **证据（`insights_report.py` §3；只用主文档 2xx 的页面，因为挑战页会污染 n = 3 这一档，见 A29）**：22,510 个 2xx 且首页有 AAAA 的站，极大似然 q = **0.866**；
  实测 / 模型：2–5 个主机 70% / 70%，6–10 个 40% / 38%，11–20 个 16% / 14%，21–50 个 0.9% / 2.1%。AAAA 站主机数中位数：美 26、日 23、英 21、法意 17、德印 11、俄 10、韩 9、中 5。
  只用页面复杂度预测各国「AAAA 站中 full 占比」，与实测 r = **0.80**；印、韩高于预测（q = 0.91 / 0.90），中、德低于预测（0.77 / 0.81）。
- **含义**：full 率大半在测页面设计。21 个主机的页面（2xx partial 站中位数）full 概率 5.6%；要到一半，q 需 0.966（无 AAAA 主机占比从 13.4% 降到 3.4%）
  → full 会长期落后于主机级就绪度。A13 的定量版。
- **数据**：`results/insights/<run>/{weakest_link,full_by_hosts_2xx}.csv`。

### A29. ✅ 更正 A10 / A14：「修一个主机名 full +6 点」里几乎全是 Cloudflare 挑战页；2xx 页面上没有单点

- **主张**：`hagen.challenges.cloudflare.com` 之所以是最大单一阻塞者，是因为数据中心爬虫被 Cloudflare 拦下时拿到的挑战页（主文档 403，恰好加载 3 个主机：
  站点自己 + challenges.cloudflare.com + 该主机）被当成了站点。它不是这些站自己页面的依赖。
- **证据（`insights_report.py` §7）**：十国榜唯一阻塞者是该主机的 3,299 站里 **98.6%** 主文档 4xx、98.1% 恰好 3 个主机，2xx 的只有 46 站；Tranco 新队列 5,224 站
  （本机 raw 为 http 补测前，结构报告为 5,243）里 **98.5%**。挑战页占 partial 站的 16%（十国榜）/ 21%（Tranco）。只看 2xx 页面重做贪心：
  Tranco full 12.7% → 最好的单个主机（ad.doubleclick.net）13.1% → 10 个 14.2% → 100 个 16.7%；十国榜 7.3% → 7.6% → 8.4% → 10.3%。
  2xx 页面上 partial 站只有 1 个阻塞者的占 17%（全部页面 30–35%），≥6 个的占一半；functional 占比 62–63%（全部页面 69–70%）。
- **含义**：(a) 测量：云上爬虫把挑战页当站点，A10 的 functional 占比、A14 的单点反事实、「30–35% 只有 1 个阻塞者」都被它抬高；论文口径的 partial 里有 1/6–1/5 是挑战页。
  (b) IPv6：结论变窄但仍成立——被挑战的 IPv6-only 访客拿到的页面依赖一个 IPv4-only 主机，站长看不见也修不了。(c) 固定队列 2026 年 full 在 2xx 页面上是 11.1%
  （全部页面 14.6%），非 2xx 页面的站 AAAA 率 51%，真实值在两者之间 → A5 的「full 加速增长」要带这个区间读；首页 AAAA 的增长不受影响。
- **数据**：`results/insights/<run>/{counterfactual_2xx,counterfactual_2xx_greedy}.csv`；图 `figures/paper_counterfactual.{pdf,png}`（已重画为 全部页面 / 仅 2xx 两个面板）。

### A30. ✅ apex 陷阱的来源：www 走 CNAME 自动拿到 AAAA，裸域名要手工加一条——记录级的默认值效应

- **证据（`insights_report.py` §4；10 国轮首页有 AAAA 的 30,637 站，陷阱 = apex 有 A 无 AAAA，6,263 站 = 20.4%）**：按落地主机所在网络的陷阱率：Cloudflare **16.0%**、
  Amazon 46.3%、Fastly 50.1%、Akamai 55.7%、Microsoft 73.2%；传统托管商 Hetzner 4.2%、OVH 9.2%。陷阱站里 45.5% 的 apex 与落地主机不在同一组织的网络上
  （Akamai 落地的 94.9%）。apex 指向 Shopify 固定地址 23.227.38.0/24 的陷阱站 **1,253**（占陷阱站 20%）；用这个地址的 AAAA 站里 56.3% 没加 AAAA。
- **机制（文档核对 2026-11-11）**：Shopify 手工接入说明里 apex 用 A 记录 23.227.38.65、AAAA 是单独一步，www 是 CNAME；Route 53 给 CloudFront 的 alias 要为 IPv6 另建一条 AAAA；
  Cloudflare 自己托管 zone 时对 apex 做 CNAME flattening。→ IPv6「不用动手就有」的地方有，「要多做一步」的地方缺。美英陷阱最多（Shopify 占美 6.4% / 英 11.4% 的站），俄罗斯最少。
- **数据**：`results/insights/<run>/apex_trap_by_provider.csv`。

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
| C10 | 原论文的依赖分类用 **VirusTotal 域名分类**（作者邮件；论文 §4.3 Fig. 9）——**但只对 396 个 span ≥ 100 站的"重击"IPv4-only 域名分类**（ads ≈175、information technology ≈70、trackers/CDN/analytics 各 ≈25），不是全量；我们对全部第三方主机分类是扩展。学术 API 已获批（2026-09-03，20,000/天）。**VT 分类挂在 FQDN 上**：`ad.doubleclick.net` 有标签而 `doubleclick.net`/`google-analytics.com`/`cloudflare.com` 为空 → 必须按 FQDN 查、空则回退 eTLD+1；厂商标签不统一（ads / advertisements / technology）→ `categorize_deps.py` 的 CLASS_RULES 按优先级归一化（泛化标签不投票）。**VT 对广告竞价/追踪像素主机覆盖不足**（top-30 拖累域 20 个无标签：match.adsrvr.org、pixel.rubiconproject.com、px4.ads.linkedin.com…）→ 兜底链 VT 具体类 > CURATED 基建表 > EasyList/EasyPrivacy（2026-09-03 快照）> 主机名 token > VT other；`source` 列可分离出 VT-only 口径对齐原论文。**2026-09-15 兜底链扩展**：主机名 token（`HOST_TOKENS`：sync/csync/cm/ssp/dsp/rtb/pixel/track…，eTLD+1 左侧标签整词匹配，source=hosttoken）+ 高拖累人工核对（klaviyo/inmobi/vimeo/disqus/parsely/hCaptcha 等 45 项入 CURATED）→ 加权 uncategorized 13.7% → 7.9%；覆盖 216,527/229,216 主机（94.5%），每日循环 `scripts/vt_daily_loop.sh`（等 00:00 UTC 配额重置自动续跑）；**✅ 2026-09-16 全覆盖 229,216 主机**（12 天，~228k 次查询）；VT-only 口径下 73% 阻塞对 uncategorized；重击主机（span ≥100）534/515/366 个 vs 原论文 396 | `code/analysis/categorize_deps.py`；`data/external/easylist-20260903/SOURCE.md` |
| C11 | **www. 入口回退（CrUX 数据集）**：apex ERR_NAME_NOT_RESOLVED → 试 `www.`；10 国轮 10,824 失败站中 3,770（34.8%）由此恢复；成功站中 www 入口占比 JP 17.7% / CN 19.9% / KR 2.7% / 欧美 ≤2.8%。Tranco 复现轮不回退（同原论文口径）。**敏感性（隔离目录，http 入口 + www 回退）**：固定队列原论文口径的 17,994 个失败站中 **2,421（13.5%，= 全榜 2.4%）用 `www.` 可打开**，这些站 AAAA 36.3% / full 22.3%（full 率高于全体：多为单主机小站）；新队列 17,113 失败站中 **2,849（16.6%，全榜 2.8%）**可打开，AAAA 34.1% / full 20.6% → 原论文 eTLD+1 入口口径把约 2.4% 可达网站计为 loading failure（两队列一致）。**用他们自己的数据交叉验证**：固定队列 www 恢复的 2,421 站中 2,190（90%）在原论文三轮里也全部失败，2024-11 的 failure_reason 为 `dnsNotFound` 2,144 站——即这些站在原论文中同样被计为 loading failure；作者代码（tmautils-core）入口固定为 `http://{eTLD+1}`，无 www 回退。**对论文标题数字的影响（重算，用我们 2026 分类作这些站的代理）**：2025-07 轮加回 2,273 个 www 可恢复站 → 损耗 18.2% → **15.9%**，AAAA 42.4 → 42.2%，full 12.6 → **12.8%**，partial 29.8 → 29.4%——损耗率被高估 2.3pp，采用率数字仅 ±0.4pp，结论不变 | `results/*_wwwfallback/summary_by_country.csv` |
| C5 | 入口协议注记：apex 无 A 记录的域名（japanpost.jp 等）按原论文口径原样访问计 loading-failure；pilot 中 6/200 | pilot failures.csv |

## 维护约定

- 新证据到达（每轮测量/分析完成）→ 更新对应条目的成熟度与数字 → 随 push 同步；
- 引用原论文行为（"他们做了/没做 X"）前，以论文原文核对，不凭数据推断下断言；
- 数字一律给出处路径，保证 report/sync 时可溯源。
