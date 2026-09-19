#!/usr/bin/env bash
# VirusTotal 每日续跑循环：等学术配额重置（00:00 UTC）→ 跑一轮 categorize_deps.py →
# 直到全部第三方主机覆盖或达到天数上限。在仓库根目录后台/tmux 运行，日志见 stdout。
#   用法: scripts/vt_daily_loop.sh [MAX_DAYS=30] [MAX_QUERIES=19500]
# 纳入哪些测量轮：下方 RUN_DIRS + data/processed/vt_run_dirs.txt（每行一个目录，可随时追加）。
set -u
cd "$(dirname "$0")/.." || exit 1
MAX_DAYS=${1:-30}; MAX_QUERIES=${2:-19500}
KEY=$(grep '^VT_API_KEY=' .env | cut -d= -f2)
[ -n "$KEY" ] || { echo "VT_API_KEY missing in .env"; exit 1; }
RUN_DIRS="--run-dir data/raw/2026-08-28_jp-conoha_tranco100k-20241016 --run-dir data/raw/2026-08-31_jp-conoha_tranco100k-20260827"

for day in $(seq 1 "$MAX_DAYS"); do
  # 等配额重置（每 30 分钟查一次 used 计数）
  while true; do
    USED=$(curl -s -H "x-apikey: $KEY" "https://www.virustotal.com/api/v3/users/$KEY" \
      | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['attributes']['quotas']['api_requests_daily']['used'])" 2>/dev/null)
    [ -n "$USED" ] && [ "$USED" -lt 1000 ] && break
    sleep 1800
  done
  echo "[$(date -u +%m-%d\ %H:%M)] quota reset (used=$USED) -> day $day run"
  OUT=$(.venv/bin/python code/analysis/categorize_deps.py $RUN_DIRS --max-queries "$MAX_QUERIES" --concurrency 6 2>&1 \
        | grep -E 'todo=|queried this run|class distribution')
  echo "$OUT"
  python3 - "$OUT" <<'PY' && { echo ALL_COVERED; break; }
import re, sys
m = re.search(r"total covered: ([\d,]+)/([\d,]+)", sys.argv[1])
sys.exit(0 if m and m.group(1) == m.group(2) else 1)
PY
  sleep 3600
done
echo VT_DAILY_LOOP_ENDED
