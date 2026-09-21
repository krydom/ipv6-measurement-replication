# results/

分析脚本产出的表格与数值结果（CSV / JSON / Markdown 表）。

每个文件应可由 `code/analysis/` 中的某个脚本从 `data/processed/` 重新生成；
请在文件名或同名 `.meta.json` 中记录生成它的脚本与输入数据版本。

- `<run>/` — 各测量轮的分国家汇总（`classify.py`）与报告（`country_report.py`）
- `dependencies/` — 依赖分类三张表：IPv4-only 阻塞者类别分布 / 分国家对照 / 可达性 × 类别
  （`dependency_report.py`，输入 resources.csv + site_classification.csv + dep_categories.csv）
- `structure/<run>/` — 结构分析：Cloudflare 前置 × IPv6、AAAA 站的 /32 前缀集中度、不可达前缀聚类、依赖数 × 分类、
  首页 vs 内链、组织类型（结构化二级域）、软失败、跨域重定向 / apex–www、第三方生态、反事实修复排序
  （`structure_report.py`，输入 resources.csv + site_classification{,_home}.csv + dep_categories.csv）
- `dns_readiness/<run>/` — DNS 链 IPv6 就绪度三层表（Web/DNS/Mail）、阻塞 zone、NS 提供商（`dns_readiness_report.py`，输入 `dns_chain.py` 输出）
- `ipv6only/<run>/` — IPv6-only 客户端实验报告（`ipv6only_report.py`）
- `asn/<run>/` — IP→ASN（RouteViews RIB + pyasn）：各国 AAAA 首页落在本土 AS / Cloudflare / 全球 CDN·云 / 其他外来 AS 的份额与 HHI、
  IPv6 提供者排名、最大托管商 × IPv6 开通率、无 AAAA 第三方主机按 ASN（`asn_report.py`，输入 resources.csv + site_classification.csv + `data/external/routeviews-*/`）
- `supply_demand/<run>/` — 供需缺口：网站侧 AAAA/full 率 vs 用户侧 IPv6 采用率（APNIC / Google / Cloudflare Radar 三源中位数），缺口、供需比、相关
  （`supply_demand.py`，输入 summary_by_country.csv + `data/external/user-side-ipv6-*/`；图 `figures/supply_demand_<run>.{pdf,png}`）
- `longitudinal/`、`cohort_compare/`、`original_paper_validation/` — 纵向、队列对照、原论文校验报告
