# 测量点（vantage）运维手册

> 日本 vantage = ConoHa VPS 的实际配置记录，也是开设其他国家 vantage 的清单。
> 脚本能做的部分见 `scripts/setup_vantage.sh`；本文补齐**脚本做不到的面板/安全层**。

## 现有 vantage：jp-conoha

| 层 | 项 | 设置 |
|---|---|---|
| 面板 | 机型 | ConoHa VPS 12GB / 6C / 100GB，Ubuntu 24.04，时计费（2026-08-28 开通） |
| 面板 | 地址 | v4 `163.44.119.182`；v6 `2400:8500:2002:3320:163:44:119:182`（原生）；AS58791 GMO Internet |
| 面板 | 安全组 | `default` 拦一切 → 追加 **IPv4v6-SSH / IPv4v6-Web / IPv4v6-ICMP** |
| 面板 | 反向 DNS | ConoHa 默认（待买域名后设 FCrDNS） |
| 系统 | 登录 | 仅密钥（本机 WSL `~/.ssh/id_ed25519`，注释 `ipv6-study`）；`/etc/ssh/sshd_config.d/99-harden.conf`：`PermitRootLogin prohibit-password`、`PasswordAuthentication no`、`KbdInteractiveAuthentication no` |
| 系统 | 用户 | `measure`（日常，sudo 免密 `/etc/sudoers.d/measure`）；root 仅密钥 |
| 系统 | 防火墙 | ufw 启用（镜像自带）：OpenSSH、80/tcp、443/tcp（v4+v6） |
| 系统 | 其他 | fail2ban（镜像自带）；nginx 80 端口研究说明页 `code/measurement/vantage_notice.html` |
| 应用 | 仓库 | `~/ipv6-measurement-replication` + `.venv`（playwright/Chromium、dnspython、tldextract） |
| 应用 | GitHub | 只读 deploy key（`~/.ssh/id_ed25519`，`ipv6-vps-deploy`）；`origin` = SSH 地址 |
| 应用 | Drive | `rclone`（`/usr/local/bin`）+ `~/.config/rclone/rclone.conf`（完整 Drive 读写令牌）→ `scripts/backup_run.sh` |
| 应用 | 不放 | VirusTotal key（仅本机 `.env`）、原论文数据（DUA） |

**权限边界**：入站只有 SSH/80/443/ICMP，且 SSH 仅密钥；出站可做的敏感操作 = 只读拉 GitHub 私库、读写 Google Drive。
机器弃用前：`rclone config delete gdrive`（或在 Google 账号撤销授权）、GitHub 删除该 deploy key。

## 新 vantage 开设清单（其他国家 / 中国本地）

1. 云商面板：Ubuntu 24.04；**确认原生 IPv6**；注入本机公钥；安全组放行 SSH/80/443/ICMP。
2. 首次登录（root）：建 `measure` + sudo 免密 + 复制 authorized_keys；写 `99-harden.conf` 禁密码；`ufw allow 80,443/tcp`。
3. `git clone`（先在 VPS 生成 deploy key 加到 GitHub）→ `bash scripts/setup_vantage.sh`（装依赖、Chromium、nginx 说明页自动填本机 IP、`curl -6` 自检、打印 ASN）。
4. 记录 ASN / 出口地址 / 机房到 CLAUDE.md §4.5 与 run 的 `meta.json`（`measure.py` 自动写 public_ips）。
5. 需要归档时才复制 `rclone.conf`；VT key 不上机。
6. 测量一律 tmux；跑完 `backup_run.sh` 归档到 Drive。

## 中国本地 vantage 注意

- 本人在境内直接测，不经 VPN；resolver 建议保持 8.8.8.8 以便与日本轮同口径（若被污染/不可达，
  记录改用的 resolver 到 meta.json）；vantage 命名 `cn-<环境>`。
