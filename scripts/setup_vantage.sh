#!/usr/bin/env bash
# 新 vantage 一键置备（Ubuntu 22.04/24.04，需 sudo）。幂等，可重复执行。
# 用法：在仓库根目录  bash scripts/setup_vantage.sh
# 之后测量：
#   tmux new -s run
#   .venv/bin/python code/measurement/measure.py --targets <csv> --vantage <名称>
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== 1/5 系统包 =="
sudo DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=600 update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=600 \
    install -y -qq git python3-pip python3-venv tmux rsync unzip curl nginx >/dev/null

echo "== 2/5 Python venv + Playwright =="
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q playwright dnspython tldextract
.venv/bin/playwright install chromium >/dev/null 2>&1 || true
sudo .venv/bin/playwright install-deps chromium >/dev/null

echo "== 3/5 防火墙（若 ufw 启用则放行 80/443）=="
if sudo ufw status | grep -q "Status: active"; then
    sudo ufw allow 80/tcp >/dev/null && sudo ufw allow 443/tcp >/dev/null
fi

echo "== 4/5 测量说明页（80 端口，自动填入本机出口 IP）=="
V4=$(curl -4 -s --max-time 8 https://api64.ipify.org || echo "n/a")
V6=$(curl -6 -s --max-time 8 https://api64.ipify.org || echo "n/a")
sed -e "s|163.44.119.182|${V4}|g" \
    -e "s|2400:8500:2002:3320:163:44:119:182|${V6}|g" \
    code/measurement/vantage_notice.html | sudo tee /var/www/html/index.html >/dev/null
sudo rm -f /var/www/html/index.nginx-debian.html
sudo systemctl enable --now nginx >/dev/null 2>&1

echo "== 5/5 自检 =="
python3 code/common/dataset_rules.py
echo -n "IPv6: "
curl -6 -sI --max-time 10 https://www.google.com | head -1 || echo "UNAVAILABLE（将以降级模式测量，仅 IPv4）"
echo "出口 IPv4=${V4}  IPv6=${V6}（记入 meta.json 的 vantage 信息）"
echo "ASN: $(curl -4 -s --max-time 8 https://ipinfo.io/org || echo 未知)"
echo "DONE — 可以开始测量。"
