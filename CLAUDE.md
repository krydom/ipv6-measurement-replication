# 多国家网站部分 IPv6 支持复现测量 — 项目上下文

> 数据集构建阶段（A 线）已在云端会话完成并于 2026-08-27 交接入库，
> 本仓库的任务是**测量阶段（B 线）**：先跑通 pilot，再全量测量，并用原论文数据做校验。
> 完整设计依据见 `docs/dataset/ipv6_dataset_report.md`（中文）/ `docs/dataset/ipv6_dataset_report_en.md`。

## 1. 项目一句话

复现 IMC 2025 论文 "Towards a Non-Binary View of IPv6 Adoption"（Thottungal Valapu &
Heidemann）的 full/partial/unavailable 分类方法，扩展为 **10 国 × 10,000 热门网站**的
国家间比较，从**日本单一测量点**发起，除 AAAA 记录外**实测 IPv6 HTTPS 连通性**。

## 2. 已锁定的设计决策（不要重新发明）

- 10 国：Japan, China, Korea, USA, Germany, India, France, Italy, UK, Russia
  （覆盖用户侧采用率 78%→低两位数的全光谱，选择依据见报告 §3）。
- **双 vantage 设计（2026-08-27 定稿）**：每个网站都测两遍——①统一从日本发起（跨国对照基线）；
  ②从该站所属国家的本地网络发起（本地视角）。日本站两者合一，只需一遍。
  "日本 vs 本地"的差异（geo-block、CDN 就近解析对 AAAA/连通性的影响）是超越原论文的
  第一类分析维度。**→ 2026-09-21 导师决定：9 国本地轮（8 国 VPS + 中国境内）全部取消**，
  论文只用日本单一 vantage；geo 维度退化为合作者 jp-home 第二 vantage 的失败站复核
  （一致率 94.7–97.9%，住宅网可达的失败站集中在中国/印度，findings A7）。
- 网站分类：IPv6-full / IPv6-partial / IPv4-only(unavailable) / loading-failure，
  与原论文对齐；另加一个新维度：**AAAA-but-unreachable**（有 AAAA 但 IPv6 HTTPS 连不通）。
- 预注册降级规则：pilot 中某国干净测量成功率 < 70% → 该国降级为 case study（重点盯中、俄）。
- 中国样本 = CrUX 头部 3,000 + Chinaz 递补 7,000（`list_source` 列），论文中做双源敏感性分析。
- （2026-08-27 决策）**adult_suspect 355 行保留**，不剔除；**government 站保留**，
  无特殊处理（双 vantage 设计已覆盖"从国内测政府站"的需求）。
- ~~**中国的本地测量由本人在中国境内直接执行**（不经 VPN），其余 8 国本地出口方式待定（见 §6）。~~
  → 已随本地轮一并取消（2026-09-21）。

## 3. 数据集规格（`data/external/ipv6-target-lists-20260827/dataset/`，不入 Git）

**主文件 `sites_10x10000_cnfixed.csv`**：100,000 行 = 10 国 × 10,000 站，零重复域名。
来源：CrUX 2026-07 分国家榜单（中国另有 Chinaz 2026-08-27 抓取）。9 国的 1 万站全部位于
本国 top-50k 档位内。分类构成：ccTLD 52,521 / CrUX 市场集中度 39,890 / Chinaz 7,000 /
人工词典 403。

| 列 | 含义 |
|---|---|
| domain | eTLD+1，测量入口 `https://{domain}/`，跟随重定向 |
| country | Japan / China / … / Russia |
| in_country_pos | 国内序号（确定性，非精确名次） |
| crux_country_bucket | 本国档位 1000/5000/10000/50000 —— **统计分层用这个** |
| crux_global_bucket / n_origins_top_bucket | 全球档位 / 人气代理指标 |
| classification_method / evidence | 分类方法与依据 |
| flags | needs_review(7104) government(3622) education(567) adult_suspect(355) 等，均为提示性 |
| list_source | crux / chinaz / both（中国敏感性分析用） |

其他文件（同目录）：`sites_pilot_200.csv`（每国 20，**从这里开跑**）；
`sites_backup_10000_cnfixed.csv`（每国 1,000 递补，loading-failure 后按序补）；
`../sources/chinaz_top.csv`（Chinaz 原始榜单）。数据集构建流水线在 `code/dataset/`
（全流程可复现，注意脚本内为原云端路径，见其 README）。

## 4. 原论文数据（已下载到本机）

数据集在 `data/external/ipv6-nonbinary-adoption-server-20241016/`：
Tranco top-100k 域名 + DNS 解析结果，三次快照（2024-11-15 / 2025-04-15 / 2025-07-23）。
两个用途：
1. **校验**：用我们的判定逻辑跑他们的域名，对比 full/partial 分类是否一致（先做这个）；
2. **纵向**：他们 2024–2025 三点 + 我们 2026 一点 = 时间序列。
原论文关键数字（对照基线）：首页 AAAA 42.4%，full 12.6%，partial 29.8%，损耗 16.8%，
只查 AAAA 不测连通，vantage 美国西部。
**离线校验已完成（2026-08-28，`code/analysis/validate_original.py`）**：我们的分类逻辑
与他们官方 full 清单三轮全部 **P=R=100%** 逐站一致；确认论文标题数字 = **2025-07-23 轮**、
分母 = 成功爬取站（42.4/12.6/29.8 逐位复现）；依赖口径 = **首页+5内链**（仅首页时 P≈87%）。
报告：`results/original_paper_validation/report.md`。

## 4.5 测量机（2026-08-28 就绪）

- **日本 vantage = ConoHa VPS**：`measure@163.44.119.182`（密钥登录，密码已禁用），
  Ubuntu 24.04 / 6C / 12GB，原生 IPv6 `2400:8500:2002:3320:163:44:119:182`，
  **AS58791 GMO Internet**（geo 库标 Osaka，以面板所选机房为准）→ 这些进 meta.json。
  仓库在 `~/ipv6-measurement-replication`，venv `.venv` 已装 playwright+dnspython+Chromium。
  同步用 deploy key `git pull`。长任务一律 tmux。完整配置与新 vantage 清单：`docs/vantage-runbook.md`。
- 本机 WSL：宿主无 IPv6，只用于开发与 IPv4 调试（§5.1 的 fallback 路线）。
- 测量礼仪：80 端口说明页已上线（`code/measurement/vantage_notice.html`，opt-out 邮箱
  krydom@g.ecc.u-tokyo.ac.jp）✅；反向 DNS 暂用 ConoHa 默认（方案 B），买域名后补 FCrDNS。
  注意：ConoHa Ubuntu 镜像自带 ufw（默认只放 SSH），新 vantage 记得 `ufw allow 80,443/tcp`。

## 5. 本环境首要任务（按序）

1. **环境自检（先做，失败则后面全部无意义）**：`curl -6 https://www.google.com -sI | head -1`
   —— WSL2 默认 NAT 网络**没有 IPv6**；失败时在 Windows 侧 `.wslconfig` 的 `[wsl2]` 段加
   `networkingMode=mirrored`（需 Win11 22H2+，`wsl --shutdown` 后重启），且宿主机网络本身要有
   IPv6。mirrored 不可用或宿主无 IPv6 → pilot 可以先在本机跑 IPv4 部分，连通性测试放到有原生
   IPv6 的研究室服务器上；全量 10 万站无论如何建议在服务器跑（约 4 天连续机器时间）。
2. **最小测量程序**（Playwright + Chromium，放 `code/measurement/`）：加载首页（30s 超时，
   networkidle）→ 记录全部请求 → hostname 去重 → A/AAAA 解析 → 对有 AAAA 的域名做 IPv6
   TCP/TLS 连通测试 → 按"每资源一行"输出 CSV 到 `data/raw/`。程序必须**可移植**（同一份代码
   在日本与各国本地 vantage 上跑，vantage 信息进目录名 meta.json 与输出列）。建议输出列：
   `site,country,in_country_pos,vantage,timestamp,initial_A,initial_AAAA,initial_ipv6_reachable,`
   `resource_domain,resource_type,resource_A,resource_AAAA,resource_ipv6_reachable,`
   `first_party,http_status,resource_url`
   注意：DNS 用固定 resolver 并记录；第三方域名跨站点大量重复，解析与连通测试要做全局缓存。
3. **跑 pilot 200 站**（先日本 vantage，本地 vantage 就绪后同 200 站再跑一遍验证可移植性）
   → 看三个门槛：整体损耗率（基线 16.8%）、中国 20 站干净成功率、
   俄罗斯 20 站干净成功率（≥70% 才保留满配额；从日本测中国的高异常率属预期，
   降级判定结合中国本地 vantage 的结果再下）。
4. **原论文数据校验**（§4 用途 1）。
5. 修正后全量：日本 vantage 10 万站 + 9 国本地 vantage 各 1 万站 ≈ **19 万次加载**
   （10–15 并发；日本侧约 4 天机器时间，本地侧每国约 0.5 天、可并行；
   存精简字段合计 ~4–8GB，不存 HAR）。第三方域解析/连通缓存按 vantage 分开建，不可跨 vantage 复用。

## 6. 未决事项（写代码前和 A/教授确认）

- resource_type 分类规则：**作者已回复（2026-09-03）——他们用 VirusTotal 域名分类**。
  方案：申请 VirusTotal **academic/research API key**（公共 API 4 次/分、500 次/天，
  对数十万第三方域不够用）→ 对全部唯一 resource_domain 做分类；申请不下来则回退
  EasyList/EasyPrivacy + 自建映射，论文中说明口径不同。→ **学术 API 已获批（2026-09-03）**，
  key 在本机 `.env`（不入 Git）；`code/analysis/categorize_deps.py` 按 FQDN 查询 + eTLD+1 回退 +
  归一化，缓存 `data/processed/vt_cache.jsonl`；每日续跑 `scripts/vt_daily_loop.sh`（等 00:00 UTC 配额重置
  自动跑一轮）；兜底链 VT 具体类 > CURATED > EasyList > 主机名 token > VT other（`source` 列可分离）；
  **✅ 2026-09-16 全覆盖 229,216 主机**；依赖报告 `code/analysis/dependency_report.py` →
  `results/dependencies/report.md`。引用义务：论文须致谢/引用 VirusTotal。
- ~~"重要资源"的范围~~ → 已决策（2026-09-03）**三层口径并报**：A 论文口径（全部资源，主口径，
  保证可比）；B 内容口径（剔除 ads/tracking，待 VT/EasyList 标签）；C 运营者口径（仅第一方，
  `class_dns_fp`）。findings A9（2026-09-16 终值）：新队列 A 15.7 / B 19.7（上界 22.7）/ C 40.2%，10 国轮 10.1 / 12.8 / 27.6%；
  partial 的 82–84% 纯被第三方拖累，只被广告拖的仅 13%。B 口径 = `classify.py` 的 `class_dns_content(_upper)` 列。
  另加 partial 严重程度维度（`partial_kind`：functional/decorative/unknown，资源类型×分类联合判定，
  findings A10：~64% functional，最大单点 Cloudflare 挑战主机无 AAAA）。
- ~~本地 vantage（决策 2026-09-06）：中国 = 本人境内直接测（约 2026-09-20）；其余 8 国 = **云 VPS**
  （候选商与顺序见 `docs/local-vantages.md`；俄罗斯付款/合规最难，备选轻量探测）；各 vantage 必须有
  原生 IPv6，`setup_vantage.sh` 置备，ASN 入 meta.json。~~
  → **2026-09-21 导师决定取消全部本地轮**（含中国境内轮）。`docs/local-vantages.md` 与
  `setup_vantage.sh` 保留作记录，不再推进；论文中说明为单 vantage（日本）设计。
- ~~adult_suspect 355 行的伦理口径~~ → 已决策保留（见 §2）。
- 第二 vantage 失败站复核：**由合作者回日本后从住宅/校园网执行**（任务书
  `docs/second-vantage-check.md`，verify_failures.py 模式 2，只需 dnspython）。
- **入口协议**：原论文用 `http://{site}` 入口（tmautils-core `tranco.py`），我们用 `https://`；
  约 1.3–1.4% 的站因此在我们这边计为失败（findings C9）。决定：主轮保持 https 不变（保证
  已跑三轮一致），**每轮 redo 后追加一次 `--scheme http --redo-failures` 补测**把 http-only 站
  捞回（measure.py 已支持）；Tranco 两轮的补测排在 10 国日本轮之后（VPS 不能并行两套浏览器）。
- apex 无 A 记录的域名：10 国轮判定 no_address 6,582（JP 2,196 = 日本样本 22%，CN 2,005）。
  `measure.py --www-fallback` 已实现（apex ERR_NAME_NOT_RESOLVED → 换新 page 试 www.{domain}，
  `entry_host` 列记录）。**决策（2026-09-05）：CrUX 数据集启用 www. 回退**（CrUX 榜单的 origin
  本就多为 www.，回退更忠实于榜单）；Tranco 复现轮保持原样不回退（与原论文同口径）。
  10 国轮已跑 `--redo-failures --www-fallback`（tmux `www10`），之后递补、出正式分国家表；
  论文中报告 `entry_host` 为 www. 的站数作为口径注记。

## 6.5 数据核对结论与代码约束（2026-08-27 全量核对）

结构核对全部通过（零重复、递补池零重叠、pilot=每国前 20、档位声明属实），
**数据集本身不修改**。写测量/分析代码时遵守：

- **punycode**：352 个 `xn--` 域名按原样拼 URL 与 SNI，不做 unicode 归一化。
- **空档位**：Chinaz 7,000 行 `crux_country_bucket` 为空 → 按档位分层时当"无档位"处理，
  中国的排名分层结论只基于 CrUX 头部 3,000。
- **`classification_method` 含 `+not_in_own_list` 的 186 行**：其 `crux_country_bucket`
  借自外国榜单（含 12 个错归 USA 的印/韩 `.edu` 大学）→ ① 排名分层分析中排除；
  ② 国家间比较做 ±186 敏感性检验。不改 CSV、不逐个改判归属。
- **~25 个疑似基础设施域**（daumcdn.net、cdnbus.bond 等）：不预删，
  交给 loading-failure → 递补池机制处理。
- pilot 分析把 government（pilot 内 35 个）与非政府站分开统计，
  中国干净成功率的 70% 降级判定按非政府站口径解读。

## 7. 仓库约定（与 README 一致）

- 数据入库策略（2026-08-29 起）：**非大文件（<50MB）且非原论文数据 → 都入库同步**
  （目标数据集、Tranco 榜单、目标清单等；私有仓库期间，公开前 filter-repo 清理）。
  原论文数据（DUA 禁分发）**永远不入库**；大体积测量原始输出仍走 rsync。
  `data/raw/` 每次测量用 `YYYY-MM-DD_<vantage>_<target-set>/` + `meta.json`。
- `results/`、`figures/` 中任何文件都要能由 `code/analysis/` 从 `data/processed/` 重新生成。
- `data/external/` 每个数据集配 `SOURCE.md`（来源、日期、许可）。

## 8. 时间线状态（2026-08-27）

数据集 ✅（已入库交接）｜ COMUNDA 数据申请已提交 ✅ ｜ 给作者的 cover note 已发 ✅（问了爬虫
配置与分类列表）｜ 原论文数据已到本机 ✅ ｜ 测量 pipeline ✅（measure.py v2 + classify +
pilot_report + plan_supplement + setup_vantage.sh）｜ **pilot（日本 vantage）✅ 2026-08-28：
损耗 10.5% < 基线 16.8%，10 国干净成功率全部 ≥70%（非政府站口径），无国家降级；
印度政府站从日本测大量超时（56%），印证双 vantage 必要性；AAAA-but-unreachable 站点级 0 例**｜
原论文数据离线校验 ✅ 2026-08-28（P=R=100%，口径全部确认）｜
**首页+5内链已实现**（`--links 5`，`source_page` 列保留双口径；50 站基准实测成本仅
**×2.5**，0.7→0.28 站/s，缓存效应）｜
**Tranco 100k 固定队列轮 ✅ 2026-08-30 跑完**（主轮 + redo；驱动自愈 2 次；
输出 724MB 在 VPS，已 rsync 到本机 `data/raw/2026-08-28_jp-conoha_tranco100k-20241016/`）：
http 补测后损耗 **18.0%**（原 20.8%；原论文 2025-07 = 18.2%），成功 82,006；首页 AAAA **44.0%** / full **14.6%** / partial 29.4%
（落地主机语义，见 findings C6）；AAAA-but-unreachable 240 站；平衡面板 75,371 站四点
full 11.5→12.0→12.4→14.8%。判定阶梯 ✅（`failure_verdicts.csv` 已入库：no_address 11,716 / server_down 3,551 /
browser_only 2,860 / dead_domain 1,978；失败中 67.9% 在原论文三轮也从未成功）；
纵向报告定稿 `results/longitudinal/report.md`；剩合作者第二 vantage 复核（任务书就绪）｜
**新队列已备好（2026-08-29）**：Tranco **W36Q9**（2026-08-27 生成，默认配置与原论文
Z3Z3G 同款）top-100k → `data/processed/tranco100k_20260827.csv`（已预置 VPS）；
与固定队列重叠仅 **67.7%**（22 个月换血 1/3）→ 固定队列答纵向、新队列答当下，
两轮互补，churn 率本身入论文 ｜
纵向分析 v1 ✅（`longitudinal.py`：四点轨迹、平衡面板转移矩阵、原论文内部噪声基线、
流失偏差；见 `results/longitudinal/report.md` 与 findings A5/A8）｜
**新队列轮 ✅ 2026-09-02**（W36Q9，主轮+redo 完成，数据已 rsync 本机
`data/raw/2026-08-31_jp-conoha_tranco100k-20260827/`）：损耗 20.0%，full **15.9%** /
AAAA **46.7%**；成对分析 `results/cohort_compare/report.md`——3 天重叠站一致率 **98.8%**
（findings C8），新晋站比跌出站更 IPv6 化（A4）；判定阶梯 ✅（dead 仅 238 vs 固定队列 1,978 → 死亡=老化产物；no_address 12,881 ≈ 新旧榜相同
→ Tranco 固有 ~13% 无地址域，findings A7/B2）；verdicts 已入库，原始数据已归档 Drive ｜
**10 国日本轮主轮 ✅ 2026-09-05**（`sites_10x10000_cnfixed.csv`，首页+5内链、12 并发，
输出 `data/raw/2026-09-02_jp-conoha_sites_10x10000_cnfixed/`）：成功 86,159，纯失败 **13.8%**
（中国 3,922 最多，预期）；redo ✅（捞回 456）→ http 补测 ✅（捞回 **1,953**，14.6%）→ 判定阶梯 ✅
（no_address 6,582 = apex 无地址为主，JP 2,196/CN 2,005；dead 仅 199）→ 初版分国家表 ✅
（findings A3：JP full 3.4% / RU 2.5% / IN 18.7% 最高；CN AAAA 不可达 199）｜
www. 回退 ✅（捞回 3,770）→ 递补 6,092 ✅（中国缺 406）→ http+www 联合 redo ✅ → 判定阶梯 ✅ →
**正式分国家报告 ✅ 2026-09-06** `results/2026-09-02_jp-conoha_sites_10x10000_cnfixed/country_report.md`
（findings A2/A3 定稿：AAAA UK 44.8 … JP 15.0 / RU 6.8；full IN 19.1 最高；CN AAAA 不可达 339；
政府站：CN 67.5% AAAA / IN 损耗 33.6%；www 入口 JP 17.7% / CN 19.9%）；原始数据归档 Drive ｜
合作者第二 vantage 复核 ✅ 固定队列（2026-09-04，一致率 97.0%，findings A7）｜
**Tranco 双队列定稿 ✅ 2026-09-07**（http 入口补测 + www 敏感性 C11 + 判定阶梯复跑；固定 loss 18.0% / AAAA 44.0 / full 14.6；新 17.1 / 45.6 / 15.7）｜
**依赖分类 ✅ 2026-09-16**（VT 全覆盖 229k 主机；B-full 固定 18.5 / 新 19.7 / 10 国 12.8%；functional partial ~70%；
广告依赖 AAAA 率仅 40–44% vs 其他类别 57–93%；本土拖累主机 RU mail.ru/yadro、JP s.yimg.jp、CN hm.baidu.com；
`results/dependencies/report.md`）｜
**结构分析 ✅ 2026-09-19**（`structure_report.py` → `results/structure/`，findings A12–A19：韩国 AAAA 站 87% 在 Cloudflare、
本土托管 IPv6 3%；full 率随依赖数指数下降（>20 主机 0.3%）；反事实——修 Cloudflare 挑战主机一个，Tranco full 15.7→22.0%；
组织类型：CN gov 67% / KR gov 0.5%；中国不可达集中在中国移动；成功站里中国 39% 非 2xx；
追加 A20 apex 陷阱（full 站 11.3% apex 有 A 无 AAAA）、A21 平台化（Cafe24 托管韩国 10.8% 站、AAAA 1%；平台站 full 0.8%）、
CF 主动关闭率（JP 20.2%）、组织级反事实（四家公司 → Tranco full 23.2%））｜
**IPv6-only 客户端实验 ✅ 2026-09-22**（6k 站，`setup_ipv6only.sh` + `measure.py --ipv6-only` → `results/ipv6only/`：「full」站 13% 打不开、
apex 无 AAAA 站仅 19.7% 能开；partial 站 98.6% 有资源实际失败但可见文本几乎不变；失败主机 90% 被 DNS 口径预测到，A23）；
DNS 链 + MX 三层就绪度 ✅（`dns_chain.py` → `results/dns_readiness/`：韩国 59.5% 头部域名 IPv6-only 解析不到、有 AAAA 站 6.1% 解析不到、MX AAAA 45% > 网页 31%，A22）；会议决策清单 `docs/meetings/2026-09-19-analysis-candidates.md` ｜
**合作者（lsh）2026-09-21**：候选 #15 供需缺口 ✅（A24：用户侧 × 网站 AAAA ρ=0.60，日本供需比 0.27，意/韩网站侧反超）、
#13 IP→ASN ✅（A25：Cloudflare 发布十国 65% 的 AAAA 首页；本土 AS 上的站 AAAA 率 11% vs 外来 47%，韩国本土 0%；`results/asn/`）｜
**各国本地轮已取消（2026-09-21 导师决定，含中国境内轮）**｜
**IMC 2026 投稿稿第一版 ✅ 2026-10-06**（`docs/paper/imc2026/`：模仿原论文结构，ACM sigconf 双盲 12 页含参考文献，主线 B 为主 + A 复现 + C 客户端视角；`tectonic main.tex` 可编译）｜
**报告按导师反馈修订 ✅ 2026-11-11**（lsh；近藤老师意见：停留在描述层面，要补「为什么」和「意味着什么」）：解释性分析 `insights_report.py` → `results/insights/`（findings A26–A30：托管方解释站点 AAAA 方差 36.7% vs 国家 6.9%，十国差异 70% 是托管构成；固定队列新开 IPv6 的站 69% 在 Cloudflare、IPv6 不是棘轮；最弱环 q = 0.866；apex 陷阱 = 记录级默认值效应）；**更正：反事实「修一个 Cloudflare 主机 +6 点」98.5% 是爬虫拿到的挑战页（403），2xx 页面上无单点（A29）**；`main.tex` 16 页，修订说明见 `docs/paper/imc2026/README.md` 文末 ｜
下一步：导师会议当面听具体意见 → 定稿；纵向转移归因（候选 #14）仍需原论文数据 ｜
作者已于 2026-09-03 回信（VirusTotal + 爬虫源码，见 `docs/correspondence.md`），我方已回复并追问 VT 细节 ｜
**路线图：`docs/roadmap.md`**。
