# figures/

论文与报告用图。与 `results/` 同样要求可复现：图由脚本生成，不手工编辑。
建议同时保存矢量（PDF/SVG）与位图（PNG）两种格式。

## 清单（2026-09-22）

| 文件 | 生成脚本 | 用在 |
|---|---|---|
| `supply_demand_<run>` | `code/analysis/supply_demand.py` | Draft A Fig.1 / B Fig.6（findings A24） |
| `asn_providers_<run>` | `code/analysis/asn_report.py` | Draft B Fig.1–2（A25） |
| `paper_trajectory` | `code/analysis/paper_figures.py` | A Fig.2：平衡面板四点（A5） |
| `paper_country_scopes` | 同上 | A Fig.3：十国 AAAA 构成 + 三口径 full（A3/A9） |
| `paper_counterfactual` | 同上 | A Fig.4 / B Fig.5：反事实修复曲线，主机级 + 组织级（A14） |
| `paper_aaaa_by_class` | 同上 | A Fig.5：依赖类别 AAAA 率（A11） |
| `paper_ipv6only` | 同上 | A Fig.7 / C Fig.4：IPv6-only 实验（A23） |
| `paper_deps_vs_class` | 同上 | B Fig.4：full 率随依赖数衰减（A13） |
| `paper_optout` | 同上 | B Fig.3：Cloudflare 主动关闭率（A12） |
| `paper_funnel` | 同上 | C Fig.1：分国家四层漏斗（A20/A22） |
| `paper_apex_trap` | 同上 | C Fig.5：apex 陷阱（A20） |
| `paper_web_vs_mx` | 同上 | C Fig.6：网页 vs 邮件（A22） |

重跑：`.venv/bin/python code/analysis/paper_figures.py`（只依赖 `results/` 下已入库的 CSV；venv 需 pandas + matplotlib）。
配色为 dataviz 参考调色板，分类色 `#2a78d6 / #eb6834 / #1baf7a`（色盲分离度已用 validate_palette 校验通过）。
