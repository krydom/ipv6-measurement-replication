# 多国家热门网站部分 IPv6 支持复现测量：数据集构建报告

**版本**：v1.0（2026-08-27）｜ **负责**：A（数据集/文献）｜ **状态**：数据集构建完成，待 B 开始测量

> 本文档面向没有跟进过前期讨论的合作者，自包含地说明：我们做了什么、拿到了什么结果、
> 每一个设计决策的依据是什么。所有提到的文件见文末清单，全部可复现。

---

## 1. 项目定位（一段话）

复现 **Thottungal Valapu & Heidemann, "Towards a Non-Binary View of IPv6 Adoption"（ACM IMC 2025）**
的网站 IPv6 完整度测量方法，并在三个维度上扩展：把测量对象从全球 Tranco top-100k 换成
**10 个国家各自的热门网站**（原论文没有国家维度）；把判定标准从"只查 AAAA 记录"升级为
**AAAA + 实际 IPv6 HTTPS 连通测试**（原论文明确只查 DNS）；把测量时间更新到 2026 年。
核心研究问题：**不同国家热门网站的 IPv6 完整度（full / partial / unavailable）是否存在系统性差异？
"首页支持 IPv6 但依赖资源仍是 IPv4-only"的部分支持现象在各国如何分布？由哪类资源造成？**

固定从日本单一测量点发起全部测量（第一阶段不用 VPN/海外 VPS），保证"网站国家"是唯一主变量。

## 2. 复现对象与相关工作

### 2.1 原论文关键事实（IMC 2025）

| 项目 | 原论文做法 |
|---|---|
| 网站列表 | Tranco 全球 top 100k（2024-10-16，ID Z3Z3G） |
| 爬取工具 | OpenWPM + Firefox，加载首页后随机点击 5 个同域内链 |
| 记录内容 | 全部 HTTP 请求、DNS 解析结果、建连 IP、重定向与响应 |
| IPv6 判定 | 只查 AAAA 记录存在性，不测实际连通 |
| 分类 | IPv4-only / IPv6-partial / IPv6-full / loading-failure |
| 核心结果 | 首页 AAAA 42.4%；**完全 IPv6-ready 仅 12.6%**；partial 29.8%；partial 网站中 75% 有 ≥3 个 IPv4-only 依赖 |
| 罪魁类别 | 广告类约占高影响 IPv4-only 域名的一半，其次 tracking / CDN / analytics |
| 损耗 | 16.8%（NXDOMAIN 12,355 + 加载失败 4,457） |
| 测量点 | 仅美国西部（住宅+学术网络）；作者自认结果可能因地而异 |
| 数据 | 公开于 ant.isi.edu/datasets/ipv6（可直接对照复现） |

### 2.2 最接近的相关工作（必须区分）

ISOC Pulse 2025 Fellowship 研究：28 国 × 约 300 站 = 8,500 站，首页域名 67% 支持 IPv6，
第三方依赖只有 47%，渲染关键资源最差（CSS 32% / JS 37% / 字体 35%）。
**我们的差异**：固定单一测量点消除地理混杂；实测连通性而非仅 DNS；每国 10,000 站的深度
（支持按排名分层）；资源类型 + first/third-party 细分；与原论文三分类直接可比。

## 3. 国家选择：10 国及其依据

选择标准三条：覆盖**用户侧 IPv6 采用率全光谱**（这样才能回答"用户侧普及是否带动内容侧部署"）；
兼顾**独立生态与全球生态**；覆盖亚洲/欧洲/北美+补充点。最终 10 国：

| 用户侧采用率* | 国家（角色） |
|---:|---|
| 72–78% | 印度（全球第一，Jio 驱动，极端检验点） |
| 65–73% | 法国（欧洲第一梯队） |
| 63% | 德国（欧洲代表） |
| 58% | 日本（测量地点+主要对象） |
| 53% | 美国（全球云/CDN 中心，市场驱动） |
| 49% | 英国（接入侧/内容侧脱节典型：Sky 2016 年全网 IPv6，但 sky.com 官网无 AAAA） |
| 45% | 中国（政策驱动+独立生态） |
| 24% | 韩国（发达国家低采用反例·亚洲） |
| 17% | 意大利（发达国家低采用反例·欧洲） |
| 低两位数 | 俄罗斯（光谱底端+独立生态） |

*来源：Google/APNIC/Cloudflare 汇总（2025-12）与 APNIC Labs（2025-04）；俄罗斯准确值待定稿时核实。

**风险预案（预注册，跑 Pilot 前定死）**：中、俄属高风险样本（GFW / 战时网络管制导致从日本
测量可能异常）。若 Pilot 中某国干净测量成功率 < 70%，该国从满配额降级为 case study 小节，
配额让给其余国家。规则先于结果确定，避免 cherry-picking 质疑。

## 4. 数据集：10 × 10,000 站

### 4.1 来源与构建流程

主源为 **CrUX（Chrome UX Report）2026 年 7 月分国家榜单**（Chrome 真实用户访问数据，
自带国家维度；Tranco 本身也以 CrUX 为输入源之一）。流程：

```text
CrUX 分国家榜单（10 国） + CrUX 全球榜单
        ↓  origin → eTLD+1 聚合（PSL；补收 bank.in / service.gov.uk）
        ↓  过滤：纯基础设施/广告技术域名、Google 各国搜索镜像、无效 TLD
        ↓  三级国家分类（见 4.2）
        ↓  排序（本国档位 → top-1000 档 origin 数 → 全球档位 → 字母序）
        ↓  每国截取前 10,000 + 递补池 1,000
```

### 4.2 三级国家分类规则（每行记录 method 与 evidence）

1. **ccTLD**（占 52.5%）：.jp/.cn/.kr/.de/.in/.fr/.it/.uk/.ru → 对应国家；
   美国专属 TLD .gov/.mil/.edu → USA；.su/.рф → Russia。港/澳/台后缀不归入中国。
   其他国家的真实 ccTLD（.tw/.br/.es 等 90+ 个）一律排除，防止串国。
2. **CrUX 市场集中度**（占 39.9%）：非 ccTLD 域名若只出现在 ≤3 国榜单，归入档位最高的国家
   （evidence 形如 `crux only in: kr(1000)`）；出现在 ≥4 国 → 全球网站，仅当命中人工词典才保留。
3. **人工词典**（约 400 条）：目标市场案例（baidu.com→China、naver.com→Korea）
   与全球公司按总部归类（google.com→USA、samsung.com→Korea、bbc.com→UK）。

已验证关键站点全部就位（yahoo.co.jp、taobao.com、flipkart.com、dailymail.com、
gosuslugi.ru 等），并抽查了各国 top 15 的合理性。

### 4.3 质量深度：9 国合格，中国不合格

判定标准：取满 10,000 站要挖到该国榜单多深。9 国的 1 万站全部落在**本国前 5 万名档位内**，
候选池是取用量的 13–66 倍（日 66万/美 54万/德 58万/印 54万/英 52万/法 48万/意 40万/俄 38万/韩 14万）。
**中国候选池仅 20,617**——CrUX 依赖 Chrome 遥测回传 Google 服务器，被 GFW 阻断后，
面板只剩"能连上 Google 的大陆用户"，前 ~2,000 名可信（qq/baidu/taobao/银行/高校），
3,000 名之后大量混入面板偏差产物（跨境电商 ERP、公司内网、代理服务、灰色站点）。

### 4.4 中国混合方案：为什么不全用 CrUX，也不全用 Chinaz

这是本数据集**最重要的设计决策**，依据如下。

**Chinaz（站长之家）榜单**按"百度权重"排序——这是按百度搜索关键词排名**估算搜索可见度**的
SEO 指标，不是流量数据。它与 CrUX 的失效区域正好互补，两边都有硬证据：

| 证据 | 数字 |
|---|---|
| CrUX 失效（尾部） | 中国池 20,617（其他国家 1/7–1/30）；尾部出现 jmcomic 系镜像、ipzan 代理等面板偏差产物 |
| Chinaz 失效（头部） | 拼多多 Chinaz **#1461**（CrUX 中国 #32）；小红书 #217（CrUX #14）；美团 #263；而起名网 yw11.com 排 #56、本地宝 #25、天气网 #32——这些 SEO 站在 CrUX 真实用户数据中根本不出现 |
| 两榜分裂度 | Chinaz 前 100 名中只有 **48 个**出现在 CrUX 中国 1 万站的任何位置 |
| 两榜头部一致性 | bilibili #7/#6、知乎 #21/#19、微博 #10/#23、携程 #12/#21（真头部高度一致，佐证各自可信区间） |

**最终方案**：中国样本 = **CrUX 头部 3,000（真实用户行为信号）+ Chinaz 递补 7,000（国内视角深度覆盖）**，
其中 633 站两榜共有。每行 `list_source` 列标注 crux/chinaz/both，论文中做数据源敏感性分析
（两个口径分别计算 IPv6 指标，验证结论稳健）。切点 3,000 也可做 2000/3000/4000 敏感性检查。

Chinaz 抓取过程：2026-08-27 抓取排行榜前 600 页 = 18,000 条，无一页失败；独立复抓第 2、350 页
逐条比对一致；eTLD+1 去重后得 12,387 个唯一域名，头部为 baidu/qq/sohu/163/eastmoney/sogou/
bilibili/so.com/douban/weibo。抓取脚本与原始分片文件均保留。

**交叉验证亮点（写论文用）**：国家 IPv6 发展监测平台（china-ipv6.cn，信通院运营）提供中国官方
**境内**口径的网站 IPv6 支持度。我们从日本测得的结果与之对比，内外视角差异本身即是发现点。

### 4.5 数据集统计（最终版 sites_10x10000_cnfixed）

- 100,000 行，10 国 × 10,000，零重复域名；另有每国 1,000 站递补池（中国递补来自 Chinaz 后续名次）。
- 分类构成：ccTLD 52,521 ｜ CrUX 集中度 39,890 ｜ Chinaz 7,000 ｜ 人工词典 403 ｜ 其他 186。
- 标签：needs_review 7,104（多国出现需人工确认，建议抽样审核）；government 3,622
  （印度 ~1,300、中国 ~1,200 为主，真实现象，分析时可做含/不含两套）；education 567；
  adult_suspect 355（是否剔除取决于伦理规范，剔除后用递补池）；cc_variant_of_global 33
  （amazon.co.jp 等，按"服务目标市场"原则保留）。
- 排序口径：`in_country_pos` 是确定性序号而非精确人气名次；**统计分析建议用
  `crux_country_bucket`（1000/5000/…/50000）作为排名分层变量**，正好支持
  "IPv6 支持度是否随排名衰减"的分层分析。

### 4.6 列定义（schema）

| 列 | 含义 |
|---|---|
| domain | eTLD+1 域名（测量入口：`https://{domain}/`，跟随重定向） |
| country | 所属国家（Japan/China/…/Russia） |
| in_country_pos | 国内序号 1–10000（确定性，非精确名次） |
| crux_country_bucket | 本国 CrUX 档位（1000/5000/10000/50000；chinaz 行为空） |
| crux_global_bucket | 全球 CrUX 档位（未上榜为空） |
| n_origins_top_bucket | 本国 top-1000 档内该域名的 origin 数（人气代理指标） |
| classification_method | ccTLD / target_market_crux / manual_curated / chinaz_rank |
| evidence | 分类依据（后缀、各国档位、chinaz 名次等） |
| flags | needs_review / government / education / adult_suspect / cc_variant_of_global / legacy_su |
| list_source | crux / chinaz / both（中国样本敏感性分析用） |

## 5. 统计效力：为什么这个规模够

双比例检验（α=0.05，功效 80%）：n=100/国可检出 ~20pp 差异；n=1,000 可检出 ~6pp；
**n=10,000 时单国比例置信区间 ±1pp**，对 RQ 级别的国家比较严重过剩——规模的真正价值在
排名分层与长尾第三方生态分析。10 国有 45 个两两比较，报告时做 Holm/BH 多重比较校正，
或按高/中/低采用组聚合。资源级分析（RQ4）的观测单位是资源域名，样本量再放大 1–2 个数量级。

## 6. 测量阶段衔接（给 B）

1. **先跑 `sites_pilot_200.csv`**（每国 20 站）打通 pipeline：
   Playwright+Chromium 加载首页 → 记录全部请求 → 提取 hostname → A/AAAA 解析 →
   **对有 AAAA 的域名做实际 IPv6 HTTPS 连通测试**（这是超越原论文的关键点）→ 输出 CSV。
2. Pilot 重点检查：中国 20 站从日本访问的异常率（geo-block/降级）、俄罗斯站可达性、
   超时与反爬情况；据此触发或不触发第 3 节的降级规则。
3. 全量 10 万站预算：首页平均 ~18s、10–15 并发 → 爬取 2–3 天 + 重试 0.5 天；
   DNS 去重后 30–50 万 hostname 数小时；连通测试半天。**单机机器时间约 4 天，日历时间留 1–2 周。**
   机器必须有原生 IPv6（先 `curl -6` 自检）。存储按"每请求一行精简字段"记录（~2–4GB），不要存 HAR。
4. 预期损耗参照原论文 16.8%（Tranco）；CrUX 口径应更低。NXDOMAIN/parked 归入 loading-failure，
   用递补池补齐。若复刻原论文"首页+5 内链"协议，成本 ×6，建议只对 10% 子样本做。
5. 原论文公开数据（ant.isi.edu/datasets/ipv6）可用于方法对齐与结果对照。

## 7. 局限（论文 limitations 素材）

CrUX 档位是数量级而非精确排名；中国样本为双口径合成（已用 list_source 支持敏感性分析）；
Chinaz 为 SEO 可见度口径（抓取日期 2026-08-27，引用需注明）；各国尾部含少量成人/垃圾域名
（已尽力打标）；单一测量点的结果不能外推到其他 vantage（这正是第二阶段多测量点的动机）；
中国 CrUX 面板偏差与从日本测量的 GFW 影响需在讨论中明确分离。

## 8. 文件清单

| 文件 | 内容 |
|---|---|
| `sites_10x10000_cnfixed.csv.gz` | **主数据集**：10 国 × 10,000 站（中国已混合补齐） |
| `sites_backup_10000_cnfixed.csv.gz` | 递补池：每国 1,000 站 |
| `sites_pilot_200.csv` | Pilot：每国前 20 站 |
| `sites_1000.csv` / `sites_backup.csv` | 轻量版（每国 100+30），快速实验用 |
| `chinaz_top.csv` | Chinaz 前 600 页抓取结果（12,387 唯一域名，含原始名次） |
| `build_dataset.py` | 主流水线（分类/排序/截取，全流程可复现） |
| `fetch_chinaz_top.py` / `merge_cn.py` | Chinaz 抓取与中国样本合并脚本 |
| `methodology.md` / `crux_quality_report.md` | 早期过程文档（本报告为汇总版） |

## 9. 主要参考

- Thottungal Valapu & Heidemann. *Towards a Non-Binary View of IPv6 Adoption.* ACM IMC 2025.
  （arXiv:2507.11678；数据 https://ant.isi.edu/datasets/ipv6）
- ISOC Pulse. *The Web Looks IPv6-Ready Until You Look Beneath the Surface.* 2026-06.
- Ruth et al. *Toppling Top Lists.* ACM IMC 2022.（榜单选择依据）
- CrUX 分国家榜单 https://github.com/InternetHealthReport/crux-top-lists-country ；
  全球榜单 https://github.com/zakird/crux-top-lists
- Chinaz 网站排行榜 https://top.chinaz.com/all/ ；国家 IPv6 发展监测平台 https://china-ipv6.cn
- IPv6 采用率：Google IPv6 Statistics；APNIC Labs；ISOC Pulse（2026-04）
