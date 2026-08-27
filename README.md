# ipv6-measurement-replication

修士实验 / 网络测量复现实验仓库。

## 研究目标

选择过去发表在 ACM IMC、USENIX Security 等主要国际会议或期刊上的网络测量研究，
**复现其测量方法**，并通过改变**测量时间 / 测量对象 / 地区**等实验条件，
观察是否能得到与原论文不同或全新的研究发现。

重点不是把原论文重跑一遍，而是：

> 复现已有方法 ＋ 扩大或改变测量范围 ＋ 做新的比较分析

## 目录结构

```
.
├── code/
│   ├── dataset/       # 目标数据集构建流水线（A 线交接，见其 README）
│   ├── measurement/   # 测量端代码：探测、抓取、扫描（对外发包的部分）
│   ├── analysis/      # 分析端代码：统计、比较、作图
│   └── common/        # 共用工具：配置、IO、地址处理、日志
├── data/
│   ├── raw/           # 原始测量输出，只增不改（不入库）
│   ├── processed/     # 清洗/聚合后的中间数据（不入库）
│   └── external/      # 第三方数据集：hitlist、RIR、地理库等（不入库）
├── results/           # 分析产出的表格与数值结果
├── figures/           # 论文/报告用图
├── docs/              # 论文选型、方法说明、实验记录
├── notebooks/         # 探索性分析
└── scripts/           # 一键运行的编排脚本
```

## 约定

- `data/` 下的实际数据文件**不提交到 Git**（见 `.gitignore`）。
  每次测量的原始输出请另行备份，仓库里只保留生成它的代码与参数。
- 每个 `data/raw/` 子目录使用 `YYYY-MM-DD_<vantage>_<target-set>/` 命名，
  并在其中放一份 `meta.json` 记录测量时间、观测点、目标集合与工具版本。
- 分析结果可复现：`results/` 与 `figures/` 中的任何文件，都应能由
  `code/analysis/` 中的某个脚本从 `data/processed/` 重新生成。

## 环境

待补充（Python 版本、依赖、外部工具如 zmap / scamper / yarrp 等）。

## 状态

- [x] 选定复现目标论文 — IMC 2025 "Towards a Non-Binary View of IPv6 Adoption"（见 `CLAUDE.md`）
- [x] 构建测量目标数据集 — 10 国 × 10,000 站（`docs/dataset/`，数据在 `data/external/`）
- [ ] 复现原始测量方法（测量 pipeline + pilot 200 站）
- [ ] 扩大 / 改变测量范围（全量 10 万站，日本测量点 + IPv6 连通实测）
- [ ] 比较分析与结论
