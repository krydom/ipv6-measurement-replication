# IMC 2026 投稿稿（docs/paper/imc2026/）

> 2026-10-10：定位改为**课程报告**，不投稿、不发表（因此不通知 Cloudflare）。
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

全部取自 `docs/findings.md`（A1–A25、C1–C11）与 `results/`；未新算任何数。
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
