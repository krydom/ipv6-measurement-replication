# ipv6-measurement-replication

修士实验 / 网络测量复现实验仓库。

## 研究内容

复现 IMC 2025 论文 **"Towards a Non-Binary View of IPv6 Adoption"**（Thottungal Valapu &
Heidemann）的 full/partial/unavailable 分类方法，并做三个扩展：

1. **对象**：Tranco 全球 100k → **10 国 × 10,000 本国热门网站**（CrUX 2026-07 构建，
   中国为 CrUX+Chinaz 双源）；
2. **方法**：原论文只查 AAAA 记录 → 我们同时**实测 IPv6 TCP/TLS 连通性**
   （`class_dns` / `class_reach` 双口径，差集 = AAAA-but-unreachable 新维度）；
3. **地区**：单一美国观测点 → 日本观测点（原计划的各国本地 vantage 轮已于 2026-09-21 取消，
   仅保留合作者 jp-home 住宅网的失败站复核作为第二视角）。

新人（或 AI 助手）从 **[SETUP.md](SETUP.md)** 开始；设计决策与任务状态见
**[CLAUDE.md](CLAUDE.md)**；**接下来做什么见 [docs/roadmap.md](docs/roadmap.md)**；
发现清单见 [docs/findings.md](docs/findings.md)；数据集构建依据见 [docs/dataset/](docs/dataset/)。

## 目录结构

```
.
├── CLAUDE.md          项目上下文：锁定决策、数据核对结论、进度（先读）
├── SETUP.md           合作者环境搭建（clone、数据放置、原论文数据申请）
├── code/
│   ├── dataset/       目标数据集构建流水线（A 线交接，存档）
│   ├── measurement/   测量端：measure.py 引擎、递补计划、Tranco 清单生成、说明页
│   ├── analysis/      分析端：classify 三层口径、纵向/队列对照、VT 依赖分类、结构分析/反事实、原论文校验
│   └── common/        共用：dataset_rules.py（数据集行级规则，统一入口）
├── data/
│   ├── raw/           测量原始输出 YYYY-MM-DD_<vantage>_<target-set>/ + meta.json（不入库）
│   ├── processed/     清洗/聚合中间数据（不入库）
│   └── external/      目标数据集、Tranco 榜单（入库同步）＋原论文数据（DUA 禁分发，自行申请）
├── results/           分析产出（pilot 报告、校验报告、汇总表）
├── figures/           论文/报告用图
├── docs/              数据集交接报告、方法学、findings.md 发现清单（论文素材）
├── notebooks/         探索性分析
└── scripts/           setup_vantage.sh 新测量点置备；backup_run.sh 大文件 Drive 归档
```

## 测量流程（每个 vantage）

```bash
bash scripts/setup_vantage.sh        # 置备（含 IPv6 自检与 80 端口研究说明页）
.venv/bin/python code/measurement/measure.py --targets <csv> --vantage <名称> [--links 5]
# → --redo-failures 重测 → plan_supplement.py 递补 → classify.py → 报告
```

详见 [code/measurement/README.md](code/measurement/README.md)。

## 环境

Python 3.10+；测量端 `playwright + dnspython + tldextract`（setup 脚本自动装）；
测量机必须有原生 IPv6。日本 vantage：ConoHa VPS（AS58791，详见 CLAUDE.md §4.5）。

## 状态（2026-09-07）

- [x] 选定复现目标论文 — IMC 2025 "Towards a Non-Binary View of IPv6 Adoption"
- [x] 构建测量目标数据集 — 10 国 × 10,000 站（含核对与分析规则固化）
- [x] 测量 pipeline — measure.py v2（首页+5内链可选、双口径、断点续跑）
- [x] Pilot 200 站（日本 vantage）— 损耗 10.5% < 基线 16.8%，10 国全部保留满配额
- [x] 原论文数据离线校验 — 分类逻辑三轮 P=R=100%，论文口径逐位复现
- [x] 新队列准备 — Tranco **W36Q9**（2026-08-27）top-100k；与固定队列（Z3Z3G, 2024-10）
      重叠仅 67.7%，固定队列答纵向变化、新队列答当下生态
- [x] Tranco 固定队列复现轮（2026-08 时间点，首页+5内链，http 入口对齐）— 损耗 18.0%（原论文 18.2%），AAAA 44.0% / full 14.6%，
      平衡面板四点单调上升；判定阶梯 ✅（失败中 68% 为 Tranco 固有非网站域，仅 2% 真死亡）；
      第二 vantage 复核 ✅（合作者 jp-home，一致率 97.0%）
- [x] Tranco 新队列轮（W36Q9）— http 对齐后 full 15.7% / AAAA 45.6%；3 天可重复性 98.8%；www 敏感性 ✅（两队列 eTLD+1 入口漏 ~2.4%）；
      新晋站比跌出站更 IPv6 化（换血推高整体水平）；判定阶梯 ✅（新榜 dead 仅 238，no_address 12.9k = Tranco 固有）
- [x] 我们的 10 国全量 — **日本轮 ✅ 2026-09-06 正式版**（递补/http/www 回退/判定阶梯；AAAA UK 44.8% … JP 15.0% / RU 6.8%；full IN 19.1% 最高；中国 AAAA 不可达 339；政府强制令可见）
- [x] 依赖分类（VirusTotal 学术 API + EasyList/curated/token 兜底）✅ 2026-09-16 — 229k 第三方主机全覆盖；B 口径 full 固定 18.5 / 新 19.7 / 10 国 12.8%（= A 的 1.26×）；
      partial 约 70% 功能性；广告依赖 AAAA 率 40–44% vs 其他类别 57–93%；本土拖累主机各国不同（`results/dependencies/report.md`）
- [x] 结构分析 ✅ 2026-09-19 — 「代理式 IPv6」（韩国 AAAA 站 87% 在 Cloudflare，本土托管 3%）、full 率随依赖数指数下降、
      反事实修复排序（Cloudflare 挑战主机一个 = Tranco full 15.7→22.0%；四家公司 23.2%）、组织类型 × IPv6、不可达前缀聚类、软失败、
      apex 陷阱（full 站 11.3%）、平台化（Cafe24/Bitrix/Shopify 决定 IPv6）、CF 主动关闭率（`results/structure/`，findings A12–A21）
- [x] IPv6-only 客户端实验 ✅ 2026-09-22（6k 站，双栈 vs IPv4 阻断；`results/ipv6only/`）— 「full」站 13% 打不开（apex 陷阱）；
      partial 站 99% 有资源实际失败但可见内容几乎不变；实际失败主机 90% 被 DNS 口径预测到（A23）
- [x] DNS 链 + MX 三层就绪度 ✅ 2026-09-19（`dns_chain.py` → `dns_readiness_report.py`，`results/dns_readiness/`）— 韩国 59.5% 头部域名 IPv6-only 解析不到；
      有 AAAA 的站 6.1% 解析不到；MX 有 AAAA 45% > 网页 31%（A22）
- 会议决策清单：`docs/meetings/2026-09-19-analysis-candidates.md`
- [x] IMC 2026 投稿稿第一版 ✅ 2026-10-06 — `docs/paper/imc2026/`（ACM 双栏双盲，12 页含参考文献；`tectonic main.tex`）
- ~~[ ] 各国本地轮（中国 = 本人境内；其余 8 国出口待定）~~ ❌ 取消 2026-09-21（导师决定）
- [x] 纵向分析（`longitudinal.py`：四点轨迹、平衡面板转移矩阵、噪声基线、死亡归类、流失偏差）
- [ ] 比较分析与论文撰写
