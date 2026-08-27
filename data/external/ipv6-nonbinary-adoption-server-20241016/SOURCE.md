# ipv6-nonbinary-adoption-server-20241016

复现目标论文的**原始作者数据集**（向作者申请获得）。

| 项 | 值 |
|---|---|
| PREDICT ID | `USC-LANDER/ipv6-nonbinary-adoption-server-20241016` |
| 提供方 | USC/ISI ANT (LANDER) — https://ant.isi.edu/ |
| 下载 URL | `https://ant.isi.edu/tracedist/GSQWGJrhPdc9j6zZeHUF/ipv6-nonbinary-adoption-server-20241016/` |
| 下载日期 | 2026-08-27 |
| 采集区间 | 2024-10-16 — 2025-07-23 |
| 体积 | 1,024,311,566 B (~977 MiB)，21 个 CSV |
| 格式 | CSV（未压缩，无表头说明见下） |
| 匿名化 | none |
| 使用协议 | `dua-ni-160816`，`commercialAllowed=true`，`archivingAllowed=false` |
| README 版本 | 15475（2026-01-21） |

> **注意：`archivingAllowed = false`** —— 不要把这份数据重新分发或提交进 Git。
> 仓库只保留派生结果与生成它的代码。
>
> **注意：下载凭据 14 天过期**（`expirationDays: 14`）。凭据不要写进仓库任何文件；
> 需要重下时向作者/LANDER 重新申请。

## 对应论文

Sulyab Thottungal Valapu and John Heidemann. 2025.
**Towards a Non-Binary View of IPv6 Adoption.** Proceedings of the ACM Internet
Measurement Conference (IMC), Oct. 2025.

## 引用要求

> Server-side IPv6 Adoption Measurement Dataset, PREDICT ID:
> USC-LANDER/ipv6-nonbinary-adoption-server-20241016. Provided by the USC/ANT
> group https://ant.isi.edu/.

## 数据生成方式（作者原文转述）

用 **OpenWPM** 爬取 **Tranco top 100k**（Top 1M 榜单日期 2024-10-16，ID `Z3Z3G`），
在九个月内重复三次测量。每轮爬取会点击首页外加 **5 个站内链接**。

## 目录与文件

三个测量轮次，每轮同构：

```
2024-11-15/   339M
2025-04-15/   332M
2025-07-23/   307M
```

| 文件 | 列 | 说明 |
|---|---|---|
| `site_rank_failure.csv` | `rank, site, failure_reason` | Tranco 排名（**从 0 开始**）；`failure_reason` 为 OpenWPM Firefox 报的错误（如 `dnsNotFound`），成功则为空 |
| `site_root_fqdn.csv` | `site, root_fqdn` | 跟随重定向链之后的落地页 FQDN |
| `site_dependencies.csv` | `site, dependency_fqdn, resource_type, count` | `(site, dependency_fqdn, resource_type) → count` 的映射；`resource_type` 为 Firefox 报的资源类型（`main_frame`、`stylesheet` 等） |
| `site_dependencies_noclick.csv` | 同上 | **仅**首页依赖，不含点击 5 个站内链接产生的依赖 |
| `fqdn_ip_asn_org.csv` | `fqdn, ip_address, asn, as_org` | DNS 解析结果；一个 FQDN 多个地址则多行。`as_org` 来自 CAIDA **AS2Org** |
| `fqdn_cname.csv` | `source, target` | CNAME 链中的单跳边（如 `example.com → example.com.cdn.cloudflare.net`） |
| `ipv6_full_he_outcome.csv` | `site, all_used_aaaa` | 仅含 **IPv6-full** 站点（故行数 ~1 万而非 10 万）。`all_used_aaaa=True` 表示加载该站所需的全部 FQDN 都实际经由 IPv6 访问 |

> 文件名里的 **`he` = Happy Eyeballs**（RFC 8305 的双栈竞速），**不是 Hurricane Electric**。
> 论文全文没有出现过 Hurricane，也没有使用 IPv6-only 观测点或 HE 隧道代理。
> 这个文件记录的是浏览器内部 Happy Eyeballs 竞速的结果：站点四类分级本身按
> **可用性**（有无 AAAA 且可经 IPv6 取到）判定，与竞速谁赢无关；
> `all_used_aaaa` 是在 IPv6-full 桶内部再按「浏览器实际用了哪个协议」二次切分。

### 已知的轮次差异

**`2025-07-23/` 缺少 `fqdn_cname.csv`**（另两轮各 ~8 MB）。
2024-11-15 与 2025-04-15 两轮各 7 个文件，2025-07-23 只有 6 个。
做跨轮次对比时，任何依赖 CNAME 链的分析只能覆盖前两轮 —— 这一点需要在方法学里显式说明。

## 完整性校验

服务器根目录提供 `.shasum` / `.shasum.fsdb` 与 `ls-lR`。
校验脚本见 `code/common/`（或 `scripts/verify_external_data.sh`）。
