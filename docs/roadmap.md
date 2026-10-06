# 路线图 / 接下来做什么（living document，2026-09-21 更新）

> 每次大轮次完成或决策变化时更新并随 push 同步。当前状态见 README 状态清单与 CLAUDE.md §8。

## 一、自动流水线（测量机上按序执行，无需人工）

**当前**：日本 vantage 的全部测量 **✅ 完成（2026-09-07）**——10 国轮正式报告、Tranco 双队列（http 对齐 + www 敏感性 + 判定阶梯）全部定稿并入库；VPS 空闲；IPv6-only 实验 ✅ 2026-09-22 跑完（A23）；**各国本地轮已于 2026-09-21 由导师决定取消**，日本 vantage 即全部测量——**测量阶段结束，转入分析收口与写作**。VT 分类 ✅ 2026-09-16 全覆盖（229,216 主机）；B 口径终值与依赖三张表已出（`results/dependencies/report.md`，findings A9/A10/A11）。

跑完后每轮固定流程（`code/measurement/README.md`）：

1. `--redo-failures` 重测 → `--scheme http --redo-failures` 捞回 http-only 站（对齐原论文 http:// 入口）
2. `verify_failures.py` 判定阶梯 → `failure_verdicts.csv` 入库
3. `plan_supplement.py` 递补池补位 → 补测
4. `classify.py --targets ...` 三层口径（论文 / 内容 / 运营者）+ 分国家汇总
   （§6.5 规则：档位分层排除 `+not_in_own_list` 186 行、中国按 `list_source` 敏感性、政府站分列）
5. 与 Tranco 两队列三方对照 → 更新 `docs/findings.md`（A2/A3/A6 升级）→ README/CLAUDE 同步推送 → Drive 归档
6. ~~两个 Tranco 轮 `--scheme http --redo-failures`~~ ✅ 2026-09-06（固定 +2,772 站、新 +2,848 站；损耗 18.0% / 17.1%）
7. ~~Tranco www 敏感性分析~~ ✅ 2026-09-07（隔离目录；两队列各恢复 2.4% / 2.8% 的全榜站点，findings C11）

## 二、需要本人（krydom）处理的外部依赖

| 事项 | 状态 | 影响 |
|---|---|---|
| 申请 VirusTotal 研究/学术 API key | ✅ 获批 2026-09-03（20k/天） | B 口径（剔除 ads/tracking）与"谁拖了后腿"分类表；公共配额（500/天）不够 |
| 回复作者（问 VT 档位与分类映射） | ✅ 已回复 2026-09-03 | 等回音决定 B 口径能否与论文对齐 |
| ~~其余 8 国本地出口方案~~ | ❌ 取消（2026-09-21 导师决定，含中国境内轮；`docs/local-vantages.md` 仅存档） | 不再下单；论文按单 vantage（日本）设计写 |
| 买域名 + 反向 DNS（FCrDNS） | ⬜ 可选 | 测量礼仪补全，不阻塞 |

## 三、合作者（与上述并行）

- `docs/second-vantage-check.md`：固定队列 ✅（2026-09-04，一致率 97.0%）；
  **新队列与 10 国轮**的 `failure_verdicts.csv` 就绪后再各跑一次（同一命令循环）。

## 四、后续大块（按序）

1. ~~**各国本地轮**（VPS，`docs/local-vantages.md`；中国约 2026-09-20 本人境内）：9 国 × 10k（`scripts/setup_vantage.sh` 一键置备，同一份代码，
   vantage 命名 `<国家码>-<环境>`）。与日本轮间隔尽量 ≤1 周，减少站点自身变化的干扰。~~
   **❌ 2026-09-21 导师决定取消**（含中国境内轮）。geo 维度改用已完成的 jp-home 第二 vantage 复核
   （findings A7：一致率 94.7–97.9%，住宅网可达的失败站集中在 CN/IN）。
2. ~~**依赖分类分析**~~ ✅ 2026-09-16：VT 全覆盖 → `categorize_deps.py` + `dependency_report.py` → 三张表
   （IPv4-only 依赖类型分布 / 分国家对照 / reach × 类别）`results/dependencies/report.md`；B 口径进 `classify.py`
   （`class_dns_content(_upper)`）与分国家主表。剩余：功能性阻塞者类别细分重算（A10 子项）。
3. ~~**结构分析**~~ ✅ 2026-09-19（导师要求「更深、能对上文献」的分析）：`structure_report.py` → `results/structure/`
   （代理式 IPv6 / 依赖数模型 / 反事实修复排序 / 组织类型 / 软失败 / 不可达前缀聚类，findings A12–A19）。
   同日追加：apex 陷阱 / 平台化 / CF 主动关闭率 / 组织级反事实（A20–A21、A12/A14 补记）。
   IPv6-only 客户端实验 ✅ 2026-09-22（A23，`results/ipv6only/`）；DNS 链 + MX 三层就绪度 ✅ 2026-09-19 晚（A22，`results/dns_readiness/`）。
   **会议决策清单：`docs/meetings/2026-09-19-analysis-candidates.md`**（论文主线 A/B/C、是否通知 Cloudflare、#13–#15 取舍）。
   候选 #15 供需缺口 ✅ 2026-09-21（lsh）：`supply_demand.py` → `results/supply_demand/`、`figures/supply_demand_*`，findings A24。
   候选 #13 IP→ASN ✅ 2026-09-21（lsh）：`asn_report.py`（RouteViews RIB 2026-09-04 + pyasn）→ `results/asn/`、`figures/asn_providers_*`，findings A25；Tranco 两队列 ✅ 同日补跑（全球榜 CF 发布 70% AAAA 首页、美国注册 AS 85%）。
4. **分析收口与作图**：国家间比较、排名分层、纵向四点、三层口径、结构/依赖/ASN/供需
   （~~日本 vs 本地 vantage 差异~~ 随本地轮取消；geo 维度仅剩 jp-home 复核 A7）。
   先收 IPv6-only 实验结果（A23）。
5. **论文撰写**：素材以 `docs/findings.md` 为准；**IMC 2026 投稿稿第一版 ✅ 2026-10-06**（`docs/paper/imc2026/main.tex`，ACM sigconf 双盲，12 页含参考文献，组合主线 B+A+C）（A 类发现 / B 类原论文边界 / C 类校准数字）。
6. 公开仓库前：按 CLAUDE.md §7 清理入库数据（filter-repo 或另开公开仓库）。

## 五、关键外部依赖一句话

VT key ✅ 已解决；~~8 国本地出口~~ 已取消（2026-09-21）。剩余外部依赖仅 IPv6-only 实验跑完（krydom 的 VPS）；
其余全是分析与写作。
