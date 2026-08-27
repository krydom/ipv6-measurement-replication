# code/dataset/

数据集构建流水线（A 线交接，2026-08-27）。产出物在
`data/external/ipv6-target-lists-20260827/`，设计依据见 `docs/dataset/ipv6_dataset_report.md`。

| 脚本 | 作用 |
|---|---|
| `build_dataset.py` | 主流水线：CrUX 分国家榜单 → 分类（ccTLD → 市场集中度 → 人工词典）→ 排序 → 截取。用法：`build_dataset.py 10000 1000` |
| `fetch_chinaz_top.py` | 抓取 Chinaz 排行榜（重跑 / 追加用），输出 page,pos,domain 分片 |
| `merge_cn.py` | 中国样本双源合并：CrUX 头部 3,000 + Chinaz 递补 7,000。用法：`merge_cn.py 3000` |

## 注意：脚本按原云端环境路径编写，未改动

这些脚本在云端会话中构建并运行，保留原样以保证与交接数据一致：

- `build_dataset.py` 硬编码了 CrUX 榜单仓库路径（`/home/claude/crux-top-lists*`）
  与输出路径（`/home/claude/ipv6-dataset/`），依赖 `tldextract`；
- `merge_cn.py` 从当前目录读 `sites_10x10000.csv` 和 `chinaz_top.csv`
  （分别对应 `data/external/ipv6-target-lists-20260827/` 下的 `intermediate/` 与 `sources/`）。

本地复现前需相应调整路径或在数据目录下运行。
