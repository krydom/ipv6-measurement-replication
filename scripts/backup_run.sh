#!/usr/bin/env bash
# 把一个测量 run 目录打包 + 校验 + 上传到 Google Drive 归档。
# 用法：bash scripts/backup_run.sh data/raw/<run目录名>
# Requires an rclone remote named gdrive. See scripts/README.md.
# ⛔ 原论文数据（ipv6-nonbinary-adoption-server-*）受 DUA 约束，禁止用本脚本上传。
set -euo pipefail
RUN_DIR="${1:?用法: backup_run.sh data/raw/<run目录名>}"
RUN_DIR="${RUN_DIR%/}"
NAME=$(basename "$RUN_DIR")
case "$NAME" in *nonbinary*) echo "拒绝：原论文数据禁止上传（DUA）"; exit 1;; esac
[ -d "$RUN_DIR" ] || { echo "目录不存在: $RUN_DIR"; exit 1; }
RCLONE=$(command -v rclone || echo "$HOME/.local/bin/rclone")
DEST="gdrive:ipv6-measurement/raw-archives"
OUT="/tmp/${NAME}.tar.gz"

echo "== 打包 $RUN_DIR -> $OUT"
tar -C "$(dirname "$RUN_DIR")" -czf "$OUT" "$NAME"
sha256sum "$OUT" > "$OUT.sha256"
ls -lh "$OUT"

echo "== 上传到 $DEST/"
"$RCLONE" copy -P "$OUT" "$DEST/"
"$RCLONE" copy "$OUT.sha256" "$DEST/"

echo "== 校验远端"
"$RCLONE" check "$OUT" "$DEST/" --checkers 1 && echo "OK: $DEST/$(basename "$OUT")"
rm -f "$OUT" "$OUT.sha256"
