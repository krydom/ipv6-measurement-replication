# SOURCE

- **数据集**：Tranco top-1M 域名榜单（新队列测量用，取 top 100k）
- **List ID**：**W36Q9**（引用时必须注明）
- **生成日期**：2026-08-27（聚合窗口 2026-07-29 → 2026-08-27，30 天）
- **下载日期**：2026-08-29
- **下载 URL**：https://tranco-list.eu/top-1m.csv.zip（永久链接 https://tranco-list.eu/list/W36Q9）
- **配置**：默认榜单 —— combinationMethod=dowdall，filterPLD=on（eTLD+1），
  providers = crux/farsight/majestic/radar/umbrella。与原论文所用 Tranco 默认配置同款
  （他们的是 2024-10-16 的 Z3Z3G）。
- **引用要求**：Le Pochat et al., "Tranco: A Research-Oriented Top Sites Ranking
  Hardened Against Manipulation" (NDSS 2019)，并注明 list ID。
- **文件**：`top-1m.csv`（rank,domain；1,000,000 行，~22MB，不入库）

用途：与固定队列（Z3Z3G，2024-10）的纵向测量互补——回答「**当下**最流行网站的
IPv6 现状」，并分离"队列老化"与"生态变化"两个效应。
目标清单生成：`code/measurement/make_tranco_targets.py --tranco-csv <本文件目录>/top-1m.csv --top 100000`
