#!/usr/bin/env bash
# IPv6-only 客户端实验的置备（在有原生 IPv6 的 vantage 上，需 sudo）。幂等。
# 原理：建一个组 v6only，用 iptables owner 匹配把该组进程的全部 IPv4 出口（loopback 除外）REJECT
#       为 net-unreachable（Chromium 报 ERR_ADDRESS_UNREACHABLE，等价于"没有 IPv4 路由"的客户端）。
#       DNS 仍走 systemd-resolved 的 127.0.0.53（loopback 放行），与真实 IPv6-only 网络里"能解析 A、连不上"一致。
# 运行测量：
#   sudo -n -g v6only .venv/bin/python code/measurement/measure.py --targets <csv> --vantage jp-conoha-v6only \
#       --ipv6-only --links 5 --www-fallback --concurrency 12
#   （sudo -g 把进程的主组换成 v6only；`sg` 在非交互 ssh 下不可用）
#   （measure.py --ipv6-only 会自检 IPv4 确实不通，否则拒绝启动）
# 撤销：sudo iptables -D OUTPUT -m owner --gid-owner v6only ! -o lo -j REJECT --reject-with icmp-net-unreachable
set -euo pipefail
getent group v6only >/dev/null || sudo groupadd v6only
sudo usermod -aG v6only "$USER"
RULE=(-m owner --gid-owner v6only ! -o lo -j REJECT --reject-with icmp-net-unreachable)
sudo iptables -C OUTPUT "${RULE[@]}" 2>/dev/null || sudo iptables -I OUTPUT 1 "${RULE[@]}"
echo "== rule:"; sudo iptables -S OUTPUT | grep -- "--gid-owner" || true
echo "== self-test (should FAIL on IPv4, succeed on IPv6):"
sudo -n -g v6only curl -4 -s --max-time 5 -o /dev/null -w "ipv4 http=%{http_code}\n" https://www.google.com || echo "ipv4 blocked (ok)"
sudo -n -g v6only curl -6 -s --max-time 8 -o /dev/null -w "ipv6 http=%{http_code}\n" https://www.google.com
sudo -n -g v6only getent hosts example.com | head -2
echo "note: 规则不持久化，重启后重跑本脚本"
