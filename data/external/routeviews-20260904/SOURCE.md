# SOURCE

RouteViews BGP RIB 快照 → pyasn IP→ASN 库（候选 #13「谁在提供各国 IPv6」，`code/analysis/asn_report.py`）。

- **来源**：University of Oregon RouteViews Project，`https://archive.routeviews.org/`
  - IPv4：`bgpdata/2026.09/RIBS/rib.20260904.0000.bz2`（route-views2 收集器，82.6 MB，sha256 `40310a87…373fb`）
  - IPv6：`route-views6/bgpdata/2026.09/RIBS/rib.20260904.0000.bz2`（route-views6 收集器，26.3 MB，sha256 `c1a9bda6…ac5`）
- **快照日期**：2026-09-04 00:00 UTC —— 取 10 国日本轮主轮窗口（2026-09-02 → 09-06）的中点。
- **下载日期**：2026-09-21。原始 `.bz2` 放 `raw/`（不入库）；可用
  `.venv/bin/pyasn_util_download.py`（或 curl 上述 URL）重新获取。
- **转换**：`pyasn_util_convert.py --single <rib> ipasn{4,6}.dat --skip-on-error`，再拼接为 `ipasn46_20260904.dat`
  （去掉第二个文件的 `;` 头）。pyasn 1.6.2。
- **AS 名称**：`asnames.json`，`pyasn_util_asnames.py` 于 2026-09-21 从 `https://bgp.potaroo.net/cidr/autnums.html` 抓取
  （格式 `"<ASN>": "<AS-NAME> - <org>, <CC>"`，最后两位为注册国家码）。
- **引用**：RouteViews Project, University of Oregon, https://www.routeviews.org/；pyasn (Hadi Asghari, https://github.com/hadiasghari/pyasn)。
- **口径注记**：RIB 给出的是 origin AS（最长前缀匹配），不是托管商法人；多 ASN 组织（Cloudflare/Google/Amazon…）在脚本里用 `ORG_MAP` 归并。
