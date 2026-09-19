# 测量数据备份与分享（Google Drive）

> 分工：GitHub = 代码/文档/小数据（<50MB，见 CLAUDE.md §7）；
> **Google Drive = 大体积原始输出的异地第三副本 + 合作者分享通道**。
> ⛔ 原论文数据（DUA `archivingAllowed=false`）两个通道都**永远禁止**。

## 布局

Drive 文件夹：`/ipv6-measurement/raw-archives/`，一轮一档：
`<run目录名>.tar.gz` + 同名 `.sha256`（下载后 `sha256sum -c` 校验）。

**下载入口（合作者从这里拿）**：https://drive.google.com/open?id=1q3eL_G-muZevUeT5VyMEWXH7L9qALmVt
打不开说明分享范围没覆盖你的账号——联系 krydom 在 Drive 上把文件夹共享给你的 Google 账号。

## 每轮跑完归档（在持有该轮数据的机器上）

```bash
bash scripts/backup_run.sh data/raw/<run目录名>
```

脚本会：tar.gz 打包 → sha256 → `rclone copy` 上传 → 远端校验 → 清理临时包。
内置拒绝上传 `*nonbinary*`（原论文数据）。

## rclone 配置（一次性）

remote 名固定为 `gdrive`（scope=drive）。首次配置：`rclone authorize "drive"`
在有浏览器的机器上完成 OAuth，然后
`rclone config create gdrive drive token '<授权输出的 JSON>'`。
把 `~/.config/rclone/rclone.conf` 复制到其他需要上传的机器（如 VPS）即可复用；
该文件含访问令牌，**不入 Git**、不放进任何共享目录。

⚠️ 当前用的是 rclone 共享 client_id，官方公告将于 **2026 年内退役**——届时按
https://rclone.org/drive/#making-your-own-client-id 自建 client_id 并重新授权
（配置好后 `rclone config update gdrive client_id ... client_secret ...`）。

## 恢复

```bash
rclone copy gdrive:ipv6-measurement/raw-archives/<name>.tar.gz .
sha256sum -c <name>.tar.gz.sha256 && tar xzf <name>.tar.gz -C data/raw/
```

## 大体积衍生数据（>50MB，不入 Git）

Drive 文件夹 `/ipv6-measurement/processed-large/`：`dns_chain_10x10000{,_mx,_blocking_ns}.csv`（DNS 链就绪度原始表，2026-09-19；
`rclone copy --include "dns_chain_10x10000*.csv" data/processed/ gdrive:ipv6-measurement/processed-large/`）。
