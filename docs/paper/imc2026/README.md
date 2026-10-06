# IMC 2026 投稿稿（docs/paper/imc2026/）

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

## 投稿前待办

1. 作者/机构（现为 Anonymous），去掉 `nonacm`、填 `\acmConference` 等 ACM 元数据（camera-ready 时）。
2. 参考文献逐条核对（尤其 Zirngibl 2023 的会议、Ruth 2022 的标题/DOI、Streibelt 2023 页码）。
3. Cloudflare 披露：§10 写了"intend to notify"，投稿前需真的发出或改措辞。
4. AS209242 的"产品档位"解释仍是猜测（脚注已注明）。
5. Table 2 的 "Users on IPv6" 列与 Fig. 3 的用户侧来源日期要与 `data/external/user-side-ipv6-20260921/SOURCE.md` 对齐。
6. artifact 声明：选 full / partial（原论文数据受 DUA 限制不能再分发 → partial）。
7. 页数仍有 ~2 页余量：可补 A18 软失败 2xx-only 敏感性（附录 C 目前只列状态码分布）与 C 线两张次要图。
