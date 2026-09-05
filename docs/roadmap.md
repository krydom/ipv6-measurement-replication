# 路线图 / 接下来做什么（living document，2026-09-03 更新）

> 每次大轮次完成或决策变化时更新并随 push 同步。当前状态见 README 状态清单与 CLAUDE.md §8。

## 一、自动流水线（测量机上按序执行，无需人工）

**当前**：10 国 × 10k 日本轮 **✅ 全部完成（2026-09-06）**，正式报告 `results/.../country_report.md`；固定队列 http 补测已续跑；VT 分类每日续跑（10 国轮主机待加入队列）。

跑完后每轮固定流程（`code/measurement/README.md`）：

1. `--redo-failures` 重测 → `--scheme http --redo-failures` 捞回 http-only 站（对齐原论文 http:// 入口）
2. `verify_failures.py` 判定阶梯 → `failure_verdicts.csv` 入库
3. `plan_supplement.py` 递补池补位 → 补测
4. `classify.py --targets ...` 三层口径（论文 / 内容 / 运营者）+ 分国家汇总
   （§6.5 规则：档位分层排除 `+not_in_own_list` 186 行、中国按 `list_source` 敏感性、政府站分列）
5. 与 Tranco 两队列三方对照 → 更新 `docs/findings.md`（A2/A3/A6 升级）→ README/CLAUDE 同步推送 → Drive 归档
6. VPS 空出后：两个 Tranco 轮各补跑一次 `--scheme http --redo-failures`（固定队列续跑中）
7. **Tranco www 敏感性分析（已决定做）**：两轮的纯失败站 → 单独目录 `…_wwwfallback/` 跑 `--www-fallback`（https）+ `--redo-failures --www-fallback --scheme http`；主目录不动，结果作为附录量化原论文入口口径的低估（C11）

## 二、需要本人（krydom）处理的外部依赖

| 事项 | 状态 | 影响 |
|---|---|---|
| 申请 VirusTotal 研究/学术 API key | ✅ 获批 2026-09-03（20k/天） | B 口径（剔除 ads/tracking）与"谁拖了后腿"分类表；公共配额（500/天）不够 |
| 回复作者（问 VT 档位与分类映射） | ✅ 已回复 2026-09-03 | 等回音决定 B 口径能否与论文对齐 |
| 其余 8 国本地出口方案 | ✅ 决定用云 VPS（2026-09-06，候选见 `docs/local-vantages.md`） | 下单前逐台核实原生 IPv6；俄罗斯合规/付款先确认 |
| 买域名 + 反向 DNS（FCrDNS） | ⬜ 可选 | 测量礼仪补全，不阻塞 |

## 三、合作者（与上述并行）

- `docs/second-vantage-check.md`：固定队列 ✅（2026-09-04，一致率 97.0%）；
  **新队列与 10 国轮**的 `failure_verdicts.csv` 就绪后再各跑一次（同一命令循环）。

## 四、后续大块（按序）

1. **各国本地轮**（VPS，`docs/local-vantages.md`；中国约 2026-09-20 本人境内）：9 国 × 10k（`scripts/setup_vantage.sh` 一键置备，同一份代码，
   vantage 命名 `<国家码>-<环境>`）。与日本轮间隔尽量 ≤1 周，减少站点自身变化的干扰。
2. **依赖分类分析**（进行中：VT 每日 19.5k 自动续跑，约 8 天覆盖两队列 160k 主机；第 1 天已出 B 口径初值与拖累表）：`categorize_deps.py` → 三张表：
   IPv4-only 依赖服务类型分布（复现原论文）、分国家对照（新）、reach × 类别（新）。
3. **分析收口与作图**：国家间比较、日本 vs 本地 vantage 差异（geo 维度）、排名分层、
   纵向四点、三层口径。
4. **论文撰写**：素材以 `docs/findings.md` 为准（A 类发现 / B 类原论文边界 / C 类校准数字）。
5. 公开仓库前：按 CLAUDE.md §7 清理入库数据（filter-repo 或另开公开仓库）。

## 五、关键外部依赖一句话

VT key 决定分析深度，8 国本地出口决定实验能否闭环——都不是代码能解决的，优先推进。
