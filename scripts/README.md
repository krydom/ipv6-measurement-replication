# scripts/

运维 / 编排脚本（分析逻辑都在 `code/`，这里只做串接与置备）：

- `setup_vantage.sh` — 新测量点一键置备（幂等）：系统依赖、venv、Playwright/Chromium、防火墙、说明页；
  用法与新 vantage 清单见 `docs/vantage-runbook.md`
- `backup_run.sh <run-dir>` — 单个 `data/raw/<run>` 目录打包 + sha256 → Google Drive
  `gdrive:ipv6-measurement/raw-archives`（拒绝原论文数据目录；约定见 `docs/backup.md`）
- `vt_daily_loop.sh [MAX_DAYS=30] [MAX_QUERIES=19500]` — VirusTotal 学术配额每日续跑：轮询 `used`
  计数等 00:00 UTC 重置 → 跑一轮 `code/analysis/categorize_deps.py` → 全部主机覆盖或到天数上限即停。
  在仓库根目录后台 / tmux 运行；纳入的测量轮 = 脚本内 RUN_DIRS + `data/processed/vt_run_dirs.txt`
