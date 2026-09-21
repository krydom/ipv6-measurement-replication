# 本地 vantage 计划（9 国本地轮）

> **❌ 已取消（2026-09-21 导师决定）**：9 国本地轮（8 国 VPS + 中国境内）不再执行，
> 论文按日本单 vantage 设计写。本文件仅作存档，以下内容不再推进。

> 决策（2026-09-06）：中国 = 本人境内直接测（约 2026-09-20 前后）；其余 8 国 = **云 VPS**。
> 每个 vantage：原生 IPv6 必须、`scripts/setup_vantage.sh` 一键置备、80 端口说明页、
> vantage 命名 `<国家码>-<商家>`，ASN/出口地址进 meta.json。每国 1 万站约 0.5 天，可并行。

## 候选服务商（以"该国有机房 + 原生 IPv6 + 时计费/月付低价"为准；下单前逐一核实 IPv6）

| 国家 | 首选 | 备选 | 备注 |
|---|---|---|---|
| Korea | Vultr Seoul | AWS Seoul（Lightsail） | Vultr 默认可勾选 IPv6 |
| USA | Vultr / Linode（Akamai）任一美国机房 | DigitalOcean | 原论文 vantage 为美西，可选 Los Angeles/Silicon Valley 对齐 |
| Germany | Hetzner（Falkenstein/Nuremberg） | Vultr Frankfurt | Hetzner 原生 /64，最便宜 |
| India | Vultr Mumbai / Delhi | Linode Mumbai、DigitalOcean Bangalore | 印度政府站从日本损耗 33.6%，本地轮最关键的一国 |
| France | Scaleway（Paris） | OVH、Vultr Paris | Scaleway IPv6 需在面板启用 |
| Italy | Linode Milan | Aruba Cloud、Seeweb | 意大利机房少，Linode Milan 有原生 IPv6 |
| UK | Linode London / Vultr London | DigitalOcean London | — |
| Russia | **最难**：Selectel / Timeweb / VDSina（本土商，海外付款常受限） | 备选：① 请俄方合作者/同学代租；② 退化为轻量探测（RIPE Atlas 俄罗斯探针做 DNS/TCP 级可达性，无法跑浏览器） | 合规与付款先确认；不成则论文中写明俄罗斯仅日本 vantage + 轻量本地探测 |
| China | 本人境内网络（不经 VPN） | — | 约 2026-09-20；resolver 保持 8.8.8.8 以同口径（不可达则记录改用的 resolver） |

## 开设顺序建议

1. **India**（最关键）→ 2. Germany/UK/France/USA/Italy/Korea（并行，各 0.5 天）→ 3. Russia（视合规）。
2. 每台开好后：`curl -6` 自检 → `setup_vantage.sh` → 先跑 `sites_pilot_200.csv` 该国 20 站验证 → 再跑该国 1 万站
   （`--targets` 用主清单 + 递补清单，`--links 5 --www-fallback`，之后 redo/http/verify 同日本轮流程）。
3. 与日本轮间隔尽量 ≤ 3 周（站点自身漂移，C7 的月速率可校正）。
4. 跑完即 `backup_run.sh` 归档、机器可删（时计费）。

## 成本估算

8 台 × 约 $6–12/月（多数只需开几天，时计费实际更低）≈ $50–100 一次性。
