# SOURCE

- **数据集**：10 国 × 10,000 热门网站测量目标列表（A 线交接包 `ipv6_dataset_package_1.zip`）
- **来源**：CrUX 2026-07 分国家榜单（via crux-top-lists / crux-top-lists-country 仓库）
  + Chinaz 排行榜前 600 页（抓取于 2026-08-27，原始分片见 `sources/chinaz_raw_pages/`）
- **接收日期**：2026-08-27（打包日期同日）
- **构建者**：A（dataset & literature），云端 Claude 会话构建
- **引用口径**：CrUX 2026-07；Chinaz captured 2026-08-27（两者均需注明日期）

## 与原始交接包的对应关系

原包中的以下内容已移入仓库其他位置（本目录只保留数据文件与清单）：

| 原包路径 | 现位置 | 是否入库 |
|---|---|---|
| `report/`, `docs/` | `docs/dataset/` | ✅ |
| `scripts/` | `code/dataset/` | ✅ |
| `CLAUDE.md` | 仓库根 `CLAUDE.md`（已适配路径） | ✅ |
| `dataset/`, `sources/`, `intermediate/` | 本目录 | ✅ 临时（2026-08-28 起） |

本目录数据在**私有仓库期间临时入库**以便合作者同步（2026-08-28 决定）；
**公开仓库前需移除并用 `git filter-repo` 清理历史**（或另开公开仓库）。
数据亦可由 `code/dataset/` 脚本 + CrUX/Chinaz 快照复现
（复现步骤见 `docs/dataset/ipv6_dataset_report.md` 及本目录 `README.md`）。

## 文件清单

- `dataset/sites_10x10000_cnfixed.csv` — **主数据集**：100,000 行（中国已双源混合）
- `dataset/sites_backup_10000_cnfixed.csv` — 递补池：每国 1,000 站
- `dataset/sites_pilot_200.csv` — Pilot：每国 20 站（测量从这里开跑）
- `dataset/sites_1000.csv` / `dataset/sites_backup.csv` — 轻量版及其递补
- `sources/chinaz_top.csv` — Chinaz 前 600 页 → 12,387 唯一域名
- `sources/chinaz_raw_pages/` — 抓取原始分片（provenance）
- `intermediate/sites_10x10000.csv`、`intermediate/sites_backup_10000.csv` — 合并前版本（中国为纯 CrUX，复现 merge_cn.py 用）
