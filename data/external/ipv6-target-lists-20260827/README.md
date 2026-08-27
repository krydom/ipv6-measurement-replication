# IPv6 多国测量数据集交接包 / Dataset Handoff Package

打包日期 / Packaged: 2026-08-27 ｜ 负责 / Owner: A (dataset & literature)

**先读这两份 / Read first**: `docs/dataset/ipv6_dataset_report.md`（中文）或
`docs/dataset/ipv6_dataset_report_en.md`（English，仓库根相对路径）——自包含说明了全部结果与设计依据。

## 目录结构 / Layout

```text
ipv6_dataset_package/
├── README.md                      本清单 / this manifest
├── report/                        交接报告（中/英） handoff report (zh/en)
│   ├── ipv6_dataset_report.md
│   └── ipv6_dataset_report_en.md
├── dataset/                       ★ 测量用数据集 datasets for measurement
│   ├── sites_10x10000_cnfixed.csv    主数据集：10 国 × 10,000 站（中国已双源混合）MAIN
│   ├── sites_backup_10000_cnfixed.csv 递补池：每国 1,000 站 backup pool
│   ├── sites_pilot_200.csv           Pilot：每国 20 站（B 从这里开始）start here
│   ├── sites_1000.csv                轻量版：每国 100 站 light version
│   └── sites_backup.csv              轻量版递补：每国 30 站
├── sources/                       中国样本来源数据 China source data
│   ├── chinaz_top.csv                Chinaz 前 600 页 → 12,387 唯一域名（含原始名次）
│   └── chinaz_raw_pages/             抓取原始分片（page,pos,domain）provenance shards
├── scripts/                       全流程可复现 reproducible pipeline
│   ├── build_dataset.py              主流水线：CrUX → 分类 → 排序 → 截取
│   ├── fetch_chinaz_top.py           Chinaz 抓取（重跑/追加用）
│   └── merge_cn.py                   中国样本合并（需 intermediate/sites_10x10000.csv）
├── intermediate/                  中间产物（复现 merge 用）intermediates
│   ├── sites_10x10000.csv            合并前版本（中国为纯 CrUX）pre-merge version
│   └── sites_backup_10000.csv
└── docs/                          过程文档（已被 report 汇总取代）superseded process docs
    ├── methodology.md
    └── crux_quality_report.md
```

## 快速上手 / Quick start

- **只想跑测量（B）**：用 `dataset/sites_pilot_200.csv` 打通 pipeline，再上
  `dataset/sites_10x10000_cnfixed.csv`。入口 URL 为 `https://{domain}/`，跟随重定向；
  测 AAAA 之外必须做实际 IPv6 HTTPS 连通测试（设计要点见报告 §6）。
- **想了解为什么这么设计**：报告 §3（国家选择）、§4.4（中国双源混合的证据）。
- **想复现数据集**：`scripts/build_dataset.py 10000 1000`（依赖 CrUX 榜单仓库与 tldextract，
  见脚本头部注释）→ `scripts/merge_cn.py 3000`。
- **列定义 / schema**：报告 §4.6。分析时用 `crux_country_bucket` 做排名分层，
  用 `list_source` 做中国样本敏感性分析。

## 数据快照 / Data snapshot

CrUX 2026-07 分国家榜单 ｜ Chinaz 抓取于 2026-08-27 ｜ 引用两者时注明日期。
CrUX per-country lists 2026-07; Chinaz captured 2026-08-27; cite both with dates.

---

> **整合注记（2026-08-27）**：本目录仅保留原交接包中的数据部分
> （`dataset/` `sources/` `intermediate/`）。上文目录结构中的 `report/` 与 `docs/`
> 已移至仓库 `docs/dataset/`，`scripts/` 已移至 `code/dataset/`，`CLAUDE.md` 已适配为
> 仓库根 `CLAUDE.md`。来源与备份要求见本目录 `SOURCE.md`。
