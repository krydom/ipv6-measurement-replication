# code/measurement/

测量端便携套件。同一份代码跑所有 vantage（日本 VPS / 中国本地 / 其余 8 国）。

## 完整流程（每个 vantage 重复）

```bash
# 0. 新机器置备（仓库根目录，需 sudo；ConoHa 镜像注意自带 ufw）
bash scripts/setup_vantage.sh

# 1. 测量（tmux 里跑；vantage 命名约定：<国家码>-<环境>，如 jp-conoha / cn-home）
tmux new -s run
.venv/bin/python code/measurement/measure.py \
    --targets data/external/ipv6-target-lists-20260827/dataset/sites_10x10000_cnfixed.csv \
    --vantage jp-conoha --concurrency 12 --out-dir data/raw/<日期>_<vantage>_<目标集>

# 2. 失败站重测一轮（区分瞬时失败与永久失败）
.venv/bin/python code/measurement/measure.py --targets <同上> --vantage <同上> \
    --out-dir <同一目录> --redo-failures

# 2.2 http 入口补测（对齐原论文 http:// 入口；只重测仍失败的站，捞回 http-only 站点）
.venv/bin/python code/measurement/measure.py --targets <同上> --vantage <同上> \
    --out-dir <同一目录> --redo-failures --scheme http

# 2.5 失败站死亡判定阶梯（权威 DNS / 裸 TCP+TLS / 轻量 HTTP，区分真死亡与反爬误伤）
.venv/bin/python code/measurement/verify_failures.py --run-dir <目录>

# 3. 纯失败站从递补池补位
.venv/bin/python code/measurement/plan_supplement.py --run-dir <目录> \
    --backup data/external/ipv6-target-lists-20260827/dataset/sites_backup_10000_cnfixed.csv
.venv/bin/python code/measurement/measure.py \
    --targets data/processed/<run名>/supplement_targets.csv --vantage <同上> --out-dir <同一目录>
# ⚠️ 递补之后的任何 --redo-failures 都要把主清单和递补清单一起传（--targets 可重复），
#    否则递补站的失败会被归档后不再重测、也不再出现在 failures.csv：
#    --targets <主清单> --targets data/processed/<run名>/supplement_targets.csv --redo-failures ...

# 4. 结果拉回主机分析（classify.py [--dep-categories data/processed/dep_categories.csv] → pilot_report.py / country_report.py → dependency_report.py 依赖三张表 → structure_report.py 结构分析；dns_chain.py → dns_readiness_report.py；IPv6-only 轮 → ipv6only_report.py）
rsync -az measure@<vps>:~/ipv6-measurement-replication/data/raw/<目录> data/raw/
```

## measure.py 要点

- 每资源一行 CSV（列定义见 CLAUDE.md §5.2），`final_url`/`main_status` 记录重定向落点。
- 断点续跑：同一 `--out-dir` 重复运行自动跳过已测站点；跨天长跑务必显式 `--out-dir`。
- DNS/IPv6 连通结果全局缓存（单次运行内）；**不同 vantage 绝不共享缓存**（geo-DNS 是研究信号）。
- 浏览器每 `--browser-restart`（默认 100）站重启，防内存泄漏；单站 150s 硬超时兜底。
- 失败分类见 `FAILURE_PATTERNS`（dns_not_found / page_timeout / connection_refused / …）。
- 无 IPv6 环境自动降级（`no_v6_vantage`），流程不中断——但正式测量必须在有原生 IPv6 的机器上。
- UA 用 Chromium 默认值（与原论文 OpenWPM 的做法一致，避免被差别对待）。

## 测量礼仪

`vantage_notice.html` 挂在每个 vantage 的 80 端口（setup_vantage.sh 自动部署并填入本机 IP），
含研究说明与 opt-out 邮箱。收到 opt-out 请求 → 域名加入排除表并在论文中说明。

## 文件

| 文件 | 作用 |
|---|---|
| `measure.py` | 测量引擎 |
| `plan_supplement.py` | loading-failure → 递补池按序补位 |
| `verify_failures.py` | 失败站复核：dead_domain / no_address / server_down / browser_only_failure |
| `make_tranco_targets.py` | Tranco 目标清单（固定队列/新队列两种模式） |
| `vantage_notice.html` | 测量说明页模板 |
