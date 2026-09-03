# 与原作者的通信记录

| 日期 | 方向 | 要点 |
|---|---|---|
| 2026-08-27 | 我方 → Sulyab Thottungal Valapu | cover note：说明复现计划，询问爬虫配置与依赖分类（service categorization）清单 |
| 2026-09-03 | 作者 → 我方 | 给出 tmautils-core 的 `openwpm.py` / `tranco.py`（commit 18d0f70）作为爬取参考，声明代码维护不佳；**IPv4-only 依赖分类使用 VirusTotal** |
| 2026-09-03 | 我方 → 作者 | 致谢；报告已大致复现（分类逐站等价 + 2026-08 复测 44.8/14.8/30.0 vs 42.4/12.6/29.8）；说明下一步（分国家、本地 vantage、连通性）；**追问 VT 用的档位与分类映射**（仓库中无此代码） |

从作者材料得到的技术结论已固化到 `docs/findings.md` C9/C10 与 CLAUDE.md §6。
待回音项：VirusTotal API 档位、category → 大类的映射规则。
