#!/usr/bin/env python3
"""
把 chinaz_top.csv 合并进 sites_10x10000.csv 的中国部分。
策略：保留 CrUX 中国样本的前 KEEP 名（真实用户信号最强的头部），
其余名额用 Chinaz 排名递补（去重、排除已在其他国家出现的域名），
并给每行加 list_source 列（crux / chinaz / both），便于做数据源敏感性分析。

用法：python3 merge_cn.py [KEEP=3000]
输出：sites_10x10000_cnfixed.csv
"""
import csv, sys, collections

KEEP = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
rows = list(csv.DictReader(open("sites_10x10000.csv")))
chinaz = list(csv.DictReader(open("chinaz_top.csv")))
hdr = list(rows[0].keys()) + ["list_source"]

others = {r["domain"] for r in rows if r["country"] != "China"}
cn_rows = [r for r in rows if r["country"] == "China"]
cn_crux_domains = {r["domain"] for r in cn_rows}
chinaz_rank = {}
for r in chinaz:
    d = r["domain"]
    if d not in chinaz_rank: chinaz_rank[d] = int(r["chinaz_rank"])

out_cn = []
for r in cn_rows[:KEEP]:
    r["list_source"] = "both" if r["domain"] in chinaz_rank else "crux"
    out_cn.append(r)
have = {r["domain"] for r in out_cn}
for d, rk in sorted(chinaz_rank.items(), key=lambda kv: kv[1]):
    if len(out_cn) >= 10000: break
    if d in have or d in others: continue
    out_cn.append({"domain": d, "country": "China", "in_country_pos": len(out_cn) + 1,
        "crux_country_bucket": "", "crux_global_bucket": "", "n_origins_top_bucket": "",
        "classification_method": "chinaz_rank", "evidence": f"chinaz #{rk}",
        "flags": "", "list_source": "chinaz"})
    have.add(d)
for i, r in enumerate(out_cn, 1): r["in_country_pos"] = i

merged = [dict(r, list_source=r.get("list_source", "crux")) for r in rows if r["country"] != "China"] + out_cn
with open("sites_10x10000_cnfixed.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=hdr); w.writeheader(); w.writerows(merged)
src = collections.Counter(r["list_source"] for r in out_cn)
print(f"China final: {len(out_cn)} sites, sources: {dict(src)}")
