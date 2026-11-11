# IMC 2026 投稿稿（docs/paper/imc2026/）

> 2026-10-10：定位改为**课程报告**，不投稿、不发表（因此不通知 Cloudflare）。
> 2026-11-11：**按导师（近藤老师）反馈修订**——报告「停留在描述层面」，要补「为什么会这样」和「这对 IPv6 普及意味着什么」。详见文末「2026-11-11 修订」一节。
> 2026-10-13：去掉审稿行号与匿名设置（`review,anonymous`），作者栏暂时留空；正文做了一轮语言修改（去破折号与口号式短句，数字、结构不变）。

模仿原论文（Thottungal Valapu & Heidemann, IMC '25）的结构与写法，按 IMC 的投稿要求写成的完整一版：
ACM `acmart` sigconf 双栏、双盲（`review,anonymous`，作者栏匿名）、含 Ethical Considerations 节与附录。
IMC 2026 CFP：正文 + 图表 ≤ 13 页，参考文献与附录不限页；投稿时需声明 artifact 可用性。
当前编译结果 **12 页含参考文献与附录**（正文约 10.5 页），还有约 2 页余量。

- `main.tex` — 正文（主线 = 决策清单建议的组合：B「IPv6 by proxy」为主，A 的复现压成 §3–§4，C 的 DNS 链 / apex 陷阱 / IPv6-only 实验作 §8）
- `refs.bib` — 33 条参考文献（DOI 已填，未逐条核对页码）
- `main.pdf` — 编译产物（`tectonic main.tex`；或 pdflatex + bibtex）
- 图：直接引用仓库 `figures/paper_*.pdf`、`supply_demand_*.pdf`、`asn_providers_*.pdf`（`\graphicspath`），不复制

## 与原论文的对应

| 原论文 | 本稿 |
|---|---|
| §1 Introduction（contributions + Ethical Considerations and Data Availability 段） | §1 同款结构 |
| §2 Related Work（每段末 *Our contribution*） | §2 同款 |
| §4.1 Measuring Servers / §4.2 分类定义 / §4.3 Which resources / §4.4 Limitations | §3 Method（3.1–3.7）、§7 Dependencies、§10 Limitations |
| Fig. 5 表（三轮） | Table 1（三轮 + 我们两轮） |
| Fig. 9 VirusTotal 类别 / Fig. 10 反事实 CDF | §7.1 类别就绪度 / Fig. 7 反事实（主机级 + 组织级） |
| §5 Cloud adoption（按云商） | §6 IPv6 by proxy（按 origin AS / CDN / 平台 / 主动关闭） |

## 数字出处

全部取自 `docs/findings.md`（A1–A25、C1–C11）与 `results/`；10 月的版本未新算任何数。**2026-11-11 修订新增的数字**全部来自
`code/analysis/insights_report.py` → `results/insights/<run>/`（findings A26–A30），见文末。
关键表：Table 2 ← `results/2026-09-02_.../country_report.md` + `results/structure/`；Table 3–4 ← `results/asn/`；
Table 5 ← `results/structure/.../platforms*.csv`；Table 6 ← `results/*/summary_by_country.csv`；
Table 7 ← `results/dns_readiness/`；Table 8 ← `results/ipv6only/`。

## 作者与分工（2026-11-10 写入 tex 的 Author Contributions 节）

作者：**Ruiyang KONG**、**Sihao LIU**（同一单位：The University of Tokyo，不列邮箱），均为东京大学硕士生；导师 Daishi KONDO 是否署名待定（tex 中留了注释行）。

| 工作 | 负责人 | 对应仓库产出 |
|---|---|---|
| 目标数据集：十国 CrUX 榜单 + Chinaz 补充、档位/flags 标注、10 万站核对 | Ruiyang | `code/dataset/`、`docs/dataset/`、`code/common/dataset_rules.py` |
| 测量机：ConoHa VPS 置备、测量礼仪说明页与 opt-out 邮箱、防火墙/安全组、Drive 归档 | Ruiyang | `scripts/setup_vantage.sh`、`scripts/backup_run.sh`、`docs/vantage-runbook.md` |
| 爬虫：Playwright 测量程序（入口协议、www 回退、判定阶梯、驱动自愈、IPv6-only 模式） | Ruiyang | `code/measurement/measure.py`、`verify_failures.py`、`plan_supplement.py`、`scripts/setup_ipv6only.sh` |
| 全部浏览器轮次：Tranco 固定/新队列、十国轮及递补、http 补测、www 敏感性、IPv6-only 实验 | Ruiyang | `data/raw/*`、`results/<run>/` |
| 原论文复现与校验（P=R=100%）、与原作者通信（爬虫配置、VirusTotal） | Ruiyang | `code/analysis/validate_original.py`、`docs/correspondence.md` |
| 三层口径分类器、纵向/队列对照、依赖分类（VT 学术 API + 兜底链）与依赖报告 | Ruiyang | `classify.py`、`longitudinal.py`、`cohort_compare.py`、`categorize_deps.py`、`dependency_report.py` |
| 结构分析（Cloudflare 前置/主动关闭、平台化、apex 陷阱、反事实排序、组织类型）、DNS 链 + MX、IPv6-only 报告 | Ruiyang | `structure_report.py`、`dns_chain.py`、`dns_readiness_report.py`、`ipv6only_report.py`，findings A1–A23 |
| 本稿第一版全文（2026-10-06） | Ruiyang | `main.tex` v1 |
| 住宅网第二 vantage 失败站复核（三轮，一致率 94.7–97.9%） | Sihao | `data/raw/*/failure_verdicts_jp-home.csv`，findings A7 |
| 供需缺口：用户侧 IPv6（APNIC/Google/Radar）× 网站侧 | Sihao | `supply_demand.py`、`results/supply_demand/`，findings A24 |
| IP→origin AS 归因（RouteViews RIB + pyasn）：本土/外来、托管商 AAAA 率、阻塞者按组织 | Sihao | `asn_report.py`、`results/asn/`，findings A25 |
| 论文图（10 张）与三条主线初稿 | Sihao | `paper_figures.py`、`figures/paper_*`、`docs/paper/draft-{A,B,C}-*.md` |
| 本稿事实核对（对照 results/ 修正数字与表述）与语言润色（2026-10-10/13） | Sihao | `main.tex` v2 |
| 导师会议：进展简报、幻灯片、讲稿，**会上由 Sihao 汇报** | Sihao | `docs/meetings/2026-09-08-*`、`2026-09-22-*` |
| 审稿、修改 | 两人 | — |

## 投稿前待办

1. 作者/机构（现为 Anonymous），去掉 `nonacm`、填 `\acmConference` 等 ACM 元数据（camera-ready 时）。
2. ~~参考文献逐条核对~~ ✅ 2026-10-10（修正 Bajpai DOI、Streibelt/Zembruzki 作者、Ruth 标题、Zeber 作者名、中国两份政策文件拆分）。
3. ~~Cloudflare 披露~~ 课程报告不发表，不通知；§10 相关句已删。
4. AS209242 的"产品档位"解释仍是猜测（脚注已注明）。
5. Table 2 的 "Users on IPv6" 列与 Fig. 3 的用户侧来源日期要与 `data/external/user-side-ipv6-20260921/SOURCE.md` 对齐。
6. artifact 声明：选 full / partial（原论文数据受 DUA 限制不能再分发 → partial）。
7. ~~A18 软失败 2xx-only 敏感性~~ ✅ 2026-10-10 已算（附录 C 第二张表；十国 full 10.1→7.3%，美国 10.5→4.7%）。C 线两张次要图仍未画。

## 2026-10-10 数字核对（只改与数据/来源明显不符之处，结构与行文保持原样）

对照 `results/`、`data/processed/*/site_classification.csv`、代码与引用原文逐条核对后的更正：
韩国本土托管 0/5,900 → 2/5,195（NAVER Cloud 注册在新加坡，算外国）；俄罗斯"本土占多数"→ 与 Cloudflare 大致持平；
解析失败 vs 不可达"一个量级"（6.1% vs 0.5%，分母不同）→ 约 4 倍（6.1% vs 1.5%）；TLS 探测"两天"→ 每次运行一次；
IPv6-only 两轮间隔 5 小时 → 2–4 小时；IPv4-only 对照组 3.6% → 1.0%（955 个对照）；摘要"98% partial 正文不变"→ 加载成功者中 98% 保留至少一半正文；
CloudFront（原论文：默认开启）与 Cloudflare 关闭 IPv6（官方文档：仅 Enterprise 可关，partial 接入 apex 无 IPv6 → 改为上界）；
原论文数据为 DUA 申请获得（非公开发布）；伦理节加载次数（最多 5 次首页尝试 / 10 次页面加载）；
另有若干 http 补测前的旧值（一致率 98.5%、96.3%、77%、81.8% 等）、Table 1 首轮日期（Nov 2024）、Table 2 分母（99.4k）、
印度前三阻塞者、"three-scope labels for 280k" → 264k 等。未改动的待人处理项（opt-out 记录、功能性阻塞者类别重算、Playwright 版本）保持原文。

## 2026-11-11 修订：回应导师反馈（补「为什么」和「意味着什么」）

导师（近藤老师）看过 2026-11-10 版后的意见：定量分析很多，但整篇停留在描述层面，没有分析结果为什么出现、对 IPv6 普及意味着什么。
本次修订不做新测量，只把已有的站点级结果按「机制」重新拆开（`code/analysis/insights_report.py` → `results/insights/`），并据此重写解释与讨论。
编译结果 **16 页**（11-10 版 13 页；正文约 13.5 页）。

### 新增的解释（每条 = 机制 + 证据 + 含义）

| # | 见解 | 关键证据 | 位置 |
|---|---|---|---|
| 1 | **IPv6 跟着托管网络走，不跟着站长或国家走**（默认值效应） | 站点级「有无 AAAA」的方差：国家解释 6.9%，托管分组解释 36.7%（5 倍），加上国家只多 2.2 点；十国之间 70% 的方差来自「站点托管在哪」，30% 来自「同类网络在该国的就绪度」（Kitagawa 分解）；日本站：Cloudflare 上 72% / Amazon 上 12% / 本土网络 2% | §3.7、§6.1、新图 `paper_hosting`（Fig. 4） |
| 2 | **用户侧不会把内容侧拉上来** | 用户侧 × 本土 AS 上的 AAAA 率 ρ = 0.19；过渡技术保证 IPv4-only 站不丢访客，成本落在接入网；日本接入侧是「改成默认」后才从 <1% 涨到约一半（JPNIC/APNIC 2018） | §5 |
| 3 | **增长也走同一条路；IPv6 不是棘轮** | 固定队列 13 个月：4,541 站新获得 AAAA（69% 在 Cloudflare）、2,804 站失去（12.5% 在 Cloudflare），净增 1,737 | §4 |
| 4 | **full 是最弱环属性** | 2xx 页面上 P(full) = q^(n−1)，q = 0.866，分档拟合良好；页面复杂度解释各国「AAAA 站中 full 占比」r = 0.80；21 个主机的页面 full 概率 6%，要到一半需 q = 0.966 | §7.2 |
| 5 | **「修一个主机名 full +6 点」是挑战页造成的**（对原稿结论的更正） | 唯一阻塞者是 `hagen.challenges.cloudflare.com` 的站，98.6%（十国榜 3,299 站）/ 98.5%（Tranco）主文档为 4xx、98% 恰好 3 个主机 = Cloudflare 给数据中心爬虫的挑战页；只看 2xx 页面，最好的单个主机只加 0.3–0.4 点，100 个主机加 3–4 点 | §7.3、重画的 `paper_counterfactual`（Fig. 8） |
| 6 | **IPv6-only 客户端卡在入口而不是页面里；apex 陷阱 = 记录级的默认值效应** | www 走 CNAME 自动拿到 AAAA，裸域名要手工加一条：落地在 Cloudflare 的站陷阱率 16%，Amazon 46% / Fastly 50% / Akamai 56% / Microsoft 73%；1,253 个陷阱站的 apex 指向 Shopify 的固定 IPv4 | §8.2–8.4 |
| 7 | **强制令 = 对范围内的站改了默认值** | 韩国 NIRS 274 站 0.4%、印度 NIC 284 站 1.8%；中国政令到了政府/运营商/教育网，没到私有云（阿里 7.5%、腾讯 6.8%） | §9 |

§10 改名为「What the Results Mean for IPv6 Adoption」，按上述见解重写（采用单位是中介而不是站点；需求不会完成迁移；进口的 IPv6 真实但窄；
full 是最弱环指标；入口层最要紧；该找谁）；局限单列为 §11。摘要、引言（新增「What we find and what it means」段）、结论同步重写。

### 对原稿结论的更正（需要两位作者都确认）

- **反事实**：摘要、§7.3、§10 里「修 Cloudflare 一个主机名，Tranco full 15.7% → 22.0%」原来被读成「一家公司一条 DNS 记录就能 +6 点」。核查后这 5,243 个站
  几乎全是爬虫被拦时拿到的挑战页，不是站点自己的页面。数字本身保留（它是全部已加载页面上的实测结果），解读改为：(a) 测量上，云上爬虫会把挑战页当成站点；
  (b) IPv6 上，被挑战的 IPv6-only 访客会拿到一个依赖 IPv4-only 主机的页面。`paper_counterfactual` 图 (b) 由「按组织」换成「只看 2xx 页面」。
- **partial 的构成**：十国榜 16%、Tranco 21% 的 partial 站是挑战页；2xx 页面上 functional 占比 62–63%（原 69–70%），单阻塞者占比 17%（原 30–35%）。已写进 §7.1 和 §11。
- **full 的纵向增长**：固定队列 2xx 页面上 2026 年 full 为 11.1%（全部页面 14.6%）；非 2xx 页面的站 AAAA 率 51%，所以真实值在两者之间。§4 加了这条提醒，原句未删。
  首页 AAAA 的增长不受影响。

### 新增 / 改动的文件

- `code/analysis/insights_report.py`（新）→ `results/insights/<run>/report.md` + CSV；§4（apex）与 §7（反事实）要读 `data/raw/<run>/resources.csv`，`--skip-raw` 可跳过。
  Tranco 新队列的本机 raw 是 http 补测前的版本，覆盖 24,606 / 24,849 个 partial 站（所以脚本里是 5,224 站，正文沿用结构报告的 5,243）。
- `code/analysis/paper_figures.py`：新增 `hosting`；`counterfactual` 重画（两个面板：全部页面 / 仅 2xx 页面）。
- `refs.bib`：新增 9 条（Nikkhah & Guérin ToN 2016；Johnson & Goldstein Science 2003；Kitagawa JASA 1955；Kawabata APNIC Blog 2018；RFC 7597；RFC 6333；
  Shopify / Route 53 / Cloudflare CNAME flattening 文档）。其中 Kitagawa 的 DOI 未填；三条文档类引用的访问日期为 2026-11。
- Author Contributions 的 Sihao Liu 段末加了一句说明本次修订的内容——**措辞请两位作者确认**。

### 留给会议 / 之后

- 候选 #14（纵向转移归因）仍未做：需要原论文三轮的依赖数据（不在这台机器上）。做了它才能回答「partial → full 是第三方补了 AAAA 还是页面变了」。
- 挑战页问题的根治办法是从住宅网或带浏览器指纹的爬虫重测一个样本；本稿只做了 2xx 过滤。
- 篇幅比 11-10 版多 3 页。若要压回去，可以移到附录的描述性段落：§4 Loading failures、§5 Entry conventions、§8.2 Mail、§7.3 National ecosystems。
