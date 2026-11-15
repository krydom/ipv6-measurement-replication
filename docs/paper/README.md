# 论文初稿（三条主线各一份，2026-09-22）+ IMC 2026 投稿稿（2026-10-06）

> **`imc2026/`：按 IMC 投稿要求（ACM sigconf 双栏、双盲、伦理节；正文+图 ≤ 13 页）、模仿原论文结构写成的完整 LaTeX 稿**，
> 主线 = 下文建议的组合（B 为主，A 作方法/复现，C 作客户端视角一节）；12 页含参考文献与附录，`main.pdf` 已编译。
> 投稿前待办见 `imc2026/README.md`。

对应 `docs/meetings/2026-09-19-analysis-candidates.md` 里等导师拍板的三条主线。三份都是英文、
完整章节结构（摘要 → 引言 → 相关工作 → 方法 → 结果 → 讨论 → 局限 → 结论 + 图表清单），
数字全部取自 `docs/findings.md` 与 `results/`，未新算任何数。IPv6-only 实验（A23，2026-09-22 出结果）
已填入三份（A §8、B §6.2/§9、C §7）。剩余 **[TODO]** 是没画的图和等导师拍板的事。

| 文件 | 主线 | 一句话 | 主要证据 | 现成程度 |
|---|---|---|---|---|
| `draft-A-nonbinary-across-countries.md` | A 国别复现 + 三层口径 | 原论文站得住且趋势延续；国别差一个量级、与用户侧无关；AAAA 基本诚实；4/5 的 partial 是第三方拖的 | A1–A11、A23、A24、C1–C11 | 最高。全部有数 |
| `draft-B-ipv6-by-proxy.md` | B 决策权已转移到平台/CDN | 十国 65% 的 AAAA 首页由 Cloudflare 发布；本土 AS 上的站 AAAA 11% vs 外来 47%（韩国本土 0%）；平台站 full 0.8%；修 CF 一个主机 15.7→22.0% | A12–A16、A21、A24、A25 | 高。全部有数；opt-out 里 AS209242 的解释待核 |
| `draft-C-ipv6-only-usability.md` | C IPv6-only 可用性（四层漏斗） | DNS 链 → 地址可达 → 依赖完整 → 入口可达，每层都刷掉一批；韩国 60% 域名 IPv6-only 解析不到；70% partial 是功能性；11% 的 full 站 apex 陷阱；邮件比网页更 IPv6 | A1、A10、A17、A20、A22、A23 | 高。§7 已用 A23 填满：13% 的 full 站 IPv6-only 打不开（apex 陷阱实测）、partial 99% 丢资源但 98% 正文不变 |

## 三条线怎么选

- **A 最稳**：复现是硕士实验的骨架，审稿人最容易接受；缺点是"卖点"分散，最亮的发现（Cloudflare 反事实）只占一小节。
- **B 最有话说**：一条线讲到底，每个表都指向"谁决定"；文献锚点清楚（Kashaf、Moura、Zembruzki）；有 actionable finding
  和负责任披露的故事。缺点是复现部分被压成一段，导师要的"复现"分量变轻。
- **C 最贴用户**：问题最直接（IPv6-only 客户端能不能用），DNS 链的结果是十国里最刺眼的数字（韩国 59.5%）。
  缺点：A23 说明 partial 的"坏"主要是广告/追踪/挑战脚本层，正文基本不受影响，所以"可用性"的说法要收敛为"资源层失败 + apex 陷阱"；
  DNS 链没查 glue，是上界。

可以组合：**B 为主线，A 的复现作 §3 一节压缩进去，C 的 DNS 链和 apex 陷阱作 B 的"本土层"一节**——
这也是 findings A22/A25 已经在讲的同一个故事（外包给美系平台的层 IPv6 高，本国自营的层低）。

## 三份共用的方法段落

方法、目标集、vantage、判定阶梯、第二 vantage 复核在 Draft A §3 写全，B/C 只做摘要引用；定稿时按选定主线
把 A §3 搬过去。

## 定稿前必须补的

1. ~~A23 IPv6-only 实验结果~~ ✅ 已填入。若要把 C 线做成主线，需要补交互级可用性指标（JS 错误/表单提交），A23 只有可见文本量。
2. ~~图~~ ✅ 2026-09-22：`code/analysis/paper_figures.py` 一次出 10 张 `figures/paper_*.{pdf,png}`（全部从 `results/` 的 CSV 生成，
   本机即可重跑），加上已有的 `supply_demand_*` 与 `asn_providers_*`，三份初稿图表清单只剩 C 线的两张次要图未画（blocking zones、partial 严重度分国家）。
3. 是否在投稿前通知 Cloudflare（A14 主机）——导师拍板。
4. 作者顺序、目标会议与页数（IMC/PAM 全文 vs TMA/CoNEXT 短文）。
5. 引用列表：正文里的 [TVH25]、Kashaf IMC'20、Moura IMC'20、Zembruzki NOMS'22、Zirngibl IMC'23、Streibelt PAM'23、
   Iordanou IMC'18、Zeber WWW'20、Jueckstock WWW'21、Pochat NDSS'19、Ruth IMC'22 均需补全 bib。
6. 软失败（A18）的 2xx-only 敏感性表要真的算一遍再放附录。

## 个人报告（2026-11-11）

导师要求每人在论文式总结之外各交一份 1–2 页 A4 的个人报告（贡献 / 习得技能 / AI 工具使用）。
Ruiyang 的版本在 `individual-report/kong_individual_report.tex`（`tectonic` 编译，两页），
内容与 `imc2026/README.md` 的分工表和 tex 的 Author Contributions 节一致；中文译文 `kong_individual_report_zh.tex`（xeCJK，Noto Sans CJK SC）供自查，不提交给导师。Sihao 的版本由其本人另写。
