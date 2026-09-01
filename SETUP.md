# 合作者环境搭建指南 / Collaborator Setup

> 本文档写给新加入的合作者，**也写给你使用的 AI 编程助手（Claude Code / Codex 等）**。
> 如果你是 AI 助手：请先完整阅读仓库根目录的 `CLAUDE.md`（项目上下文与已锁定的设计决策），
> 再按本文档核对数据就位情况；`data/` 下的一切永远不要提交进 Git。

## 1. 从 GitHub 同步代码

仓库是**私有**的，需要仓库所有者（krydom）先把你的 GitHub 账号加为 collaborator。

```bash
# HTTPS（推荐配合 gh auth login 或 PAT）
git clone https://github.com/krydom/ipv6-measurement-replication.git
# 或 SSH
git clone git@github.com:krydom/ipv6-measurement-replication.git

cd ipv6-measurement-replication
```

日常同步：`git pull`。提交前先 `git pull --rebase`，推送 `git push`。
**约定**：`data/` 下的实际数据文件原则上不入库（`.gitignore` 已配置，只放行
`README.md` / `SOURCE.md` / `meta.json`），不要用 `git add -f` 强加数据文件。
唯一例外：自建目标数据集 `data/external/ipv6-target-lists-20260827/`
在私有仓库期间临时入库（见 §2）；原论文数据受 DUA 约束**永远不入库**。

## 2. 目标数据集（随仓库同步，无需单独获取）

自建目标数据集 `data/external/ipv6-target-lists-20260827/` **已直接入库**
（私有仓库期间的临时安排，公开前会连同历史一起移除），`git clone` / `git pull`
即可拿到，无需额外步骤。目录内容：

```
data/external/ipv6-target-lists-20260827/
├── README.md            原交接包清单
├── SOURCE.md            来源、构成与文件说明
├── dataset/             ★ 测量目标列表（主 10 万站 / 递补池 / pilot 200 / 轻量版）
├── sources/             中国样本来源（Chinaz 榜单及原始抓取分片）
└── intermediate/        合并前中间产物（复现 merge 用）
```

### 验证数据就位（AI 助手请务必执行）

```bash
python3 code/common/dataset_rules.py
```

预期输出（逐字符一致）：

```
total=100000  not_in_own_list=186  stratifiable=92814  excluded=7186
```

再抽查行数：

```bash
wc -l data/external/ipv6-target-lists-20260827/dataset/sites_10x10000_cnfixed.csv   # 100001
wc -l data/external/ipv6-target-lists-20260827/dataset/sites_pilot_200.csv          # 201
```

输出不符 → 本地改动了数据或 pull 不完整，先解决再继续任何工作。

## 3. 原论文数据（需自行申请，**不随包分发**）

复现目标论文的作者数据集 `USC-LANDER/ipv6-nonbinary-adoption-server-20241016`
（~977 MB）受 DUA 约束 **`archivingAllowed = false`，禁止再分发**——
我们不能发给你，需要你自己向 USC/ISI ANT 组申请：

1. 入口：https://ant.isi.edu/datasets/ipv6/ （LANDER/PREDICT 数据申请流程；
   下载凭据 14 天过期，拿到后尽快下载）。
2. 下载后放到 `data/external/ipv6-nonbinary-adoption-server-20241016/`，
   目录结构为三个轮次 `2024-11-15/ 2025-04-15/ 2025-07-23/`。
3. 字段说明、已知的轮次差异（2025-07-23 缺 `fqdn_cname.csv`）、引用要求
   见该目录下的 `SOURCE.md`（已随仓库分发）。

没有这份数据不影响跑测量 pipeline 与 pilot，只影响"原论文数据校验"这一步
（`CLAUDE.md` §5.4）。

## 3.5 测量原始数据（大文件，Google Drive 归档）

每轮测量的原始输出（resources.csv 等，数百 MB/轮）不入 Git，归档在 Drive：
**https://drive.google.com/open?id=1q3eL_G-muZevUeT5VyMEWXH7L9qALmVt**
下载 `<run>.tar.gz` 与 `.sha256` 后：`sha256sum -c` 校验 → `tar xzf` 解到 `data/raw/`。
详见 `docs/backup.md`。日常分析通常不需要它们——分类结果与汇总表已在仓库
`data/processed/` 与 `results/` 里。

## 4. 运行环境

- Python 3.10+；`code/common/dataset_rules.py` 无第三方依赖。
- 数据集构建脚本（`code/dataset/`）依赖 `tldextract`，且按原云端路径编写，
  **不需要在本地重跑**（见 `code/dataset/README.md`）。
- 测量端依赖（Playwright + Chromium 等）随 `code/measurement/` 的实现补充，
  以该目录 README 为准。
- 测量机必须有原生 IPv6：`curl -6 https://www.google.com -sI | head -1` 须返回 200。

## 5. 目录速查

| 位置 | 内容 | 入库 |
|---|---|---|
| `CLAUDE.md` | 项目上下文、锁定决策、任务顺序（**先读**） | ✅ |
| `docs/dataset/` | 数据集交接报告（中/英）、方法学、CrUX 质量评估 | ✅ |
| `code/common/dataset_rules.py` | 数据集行级规则（加载/分层筛选/敏感性），测量与分析统一入口 | ✅ |
| `code/dataset/` | 数据集构建流水线（存档用） | ✅ |
| `data/external/ipv6-target-lists-20260827/` | 测量目标列表（随 clone 同步） | ✅ 临时 |
| `data/external/ipv6-nonbinary-adoption-server-20241016/` | 原论文数据（自行申请） | ❌ |
| `data/raw/` | 测量原始输出，`YYYY-MM-DD_<vantage>_<target-set>/` + `meta.json` | ❌ |
