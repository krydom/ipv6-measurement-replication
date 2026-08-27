# 10 国 × 100 站数据集：构建方法说明

生成日期：2026-08-26 ｜ 生成脚本：`build_dataset.py`（可完整复现）

## 1. 数据来源

- **CrUX（Chrome UX Report）分国家热门网站榜单**，2026-07 月度快照，取自
  [InternetHealthReport/crux-top-lists-country](https://github.com/InternetHealthReport/crux-top-lists-country)。
  CrUX 基于 Chrome 真实用户访问，自带国家维度，是近年 IMC 等会议推荐的榜单来源
  （参见 Toppling Top Lists, IMC 2022；原论文所用 Tranco 榜单本身也把 CrUX 作为输入源之一）。
- **CrUX 全球榜单**（[zakird/crux-top-lists](https://github.com/zakird/crux-top-lists)）用于全球排名交叉参照。
- 10 国代码：jp cn kr us de in fr it gb ru。

## 2. 处理流程

1. **origin → eTLD+1 聚合**：CrUX 条目是 origin（如 `https://m.search.naver.com`），用
   Public Suffix List（tldextract）聚合到可注册域名（`naver.com`）。
   补充了 PSL 未收录的两个新命名空间：`bank.in`（印度央行银行域名空间）、`service.gov.uk`。
2. **过滤非"真实网站"**：纯基础设施/广告技术域名（googleapis、doubleclick、cloudfront 等
   45 个）、Google 各国搜索镜像（google.co.jp 等）、无效 TLD、IP 直连条目。
3. **三级国家分类**（对应实验计划的 Level 1–3，每行记录 `classification_method` 与 `evidence`）：
   - **Level 1 `ccTLD`**：.jp .cn .kr .de .in .fr .it .uk .ru →对应国家；
     美国专属 TLD .gov/.mil/.edu → USA；.su/.рф → Russia。
     香港/台湾/澳门后缀不归入中国（本研究"中国"指大陆网络生态）。
   - **Level 2 `target_market_crux`（CrUX 市场集中度）**：非 ccTLD 域名若只出现在 ≤3 个国家
     的榜单中，归入其排名档位最高的国家，evidence 记录各国档位（如 `crux only in: kr(1000)`）。
     出现在 ≥4 国榜单 → 判为全球网站，除非命中人工词典，否则排除。
   - **Level 3 `manual_curated`（人工词典）**：约 400 条人工规则，覆盖两类：
     (a) 计划中的目标市场案例（baidu.com→China、naver.com→Korea 等）；
     (b) 全球网站按总部归类（google.com→USA、samsung.com→Korea、sap.com→Germany、
     bbc.com/dailymail.com→UK 等）。
4. **国内排序与截取**：按（本国档位 → 本国 top-1000 档 origin 数 → 全球档位 → origin 总数 → 字母序）
   排序，每国取前 100。**注意**：CrUX 的 rank 是数量级档位（1000/5000/10000/…），
   `in_country_pos` 是本方法下的确定性序号，不是精确人气名次。

## 3. 输出文件

| 文件 | 内容 |
|---|---|
| `sites_1000.csv` | 正式数据集，10 国 × 100 站 |
| `sites_pilot_200.csv` | 每国前 20，Pilot 用（可直接交给 B 跑） |
| `sites_backup.csv` | 每国第 101–130 名，审核剔除后按序递补 |
| `build_dataset.py` | 全流程脚本，重跑可复现 |

列：`domain, country, in_country_pos, crux_country_bucket, crux_global_bucket,
n_origins_top_bucket, classification_method, evidence, flags`

## 4. flags 说明（供 A 审核）

- `needs_review`（63 行）：CrUX 集中度规则分类但出现在 ≥3 国榜单，归属需人工确认。
- `government`（96 行，其中印度 44）：政府类站点。印度热门网站中政府门户占比高是真实现象，
  保留但打标，便于后续做"含/不含政府站"两套统计。
- `adult_suspect`（11 行）：疑似成人内容（关键词匹配，不完备）。是否保留由你们的伦理规范决定，
  剔除后用 backup 递补。
- `cc_variant_of_global`（14 行）：全球公司的本国站点（amazon.co.jp、amazon.de、ebay.co.uk 等）。
  按"服务目标市场"原则保留——它们是该国用户真实使用的热门网站；论文中说明这一决策即可。

## 5. 已知局限（建议写入论文 limitations）

1. **中国榜单偏差**：CrUX 依赖 Chrome 用户数据，中国大陆样本仅 ~7 万 origin
   （其他国家 60–100 万），且偏向跨境电商/技术人群。已用人工词典校正头部；
   建议在论文中说明，必要时用国内榜单交叉验证。
2. CrUX 档位是数量级而非精确排名；"每国前 100"应理解为"每国最热门的约 100 个网站"。
3. 少数域名的主要入口在子域名（如 service.gov.uk 家族），B 的爬虫应从
   `https://{domain}/` 出发并跟随重定向；无法访问的记为 loading-failure 后用 backup 递补。
