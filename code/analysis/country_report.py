#!/usr/bin/env python3
"""10 国日本轮分国家报告（正式版）。

输入 classify.py 的 site_classification.csv（须用 --targets 联结 flags/档位/list_source）与
run 目录的 failure_verdicts.csv、resources.csv（entry_host）。
输出 results/<run名>/country_report.md：
  1. 分国家主表（论文口径 / reach / 运营者口径 / 功能性 partial / AAAA-but-unreachable / www 入口）
  2. 失败解剖（判定阶梯）分国家
  3. 政府站 vs 非政府站（flags）
  4. 排名分层（crux_country_bucket；排除 +not_in_own_list 与空档位，§6.5）
  5. 中国双源敏感性（list_source）；±186 敏感性
用法：
  python code/analysis/country_report.py --run-dir data/raw/2026-09-02_jp-conoha_sites_10x10000_cnfixed
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "code/common"))
from dataset_rules import has_domestic_bucket, is_not_in_own_list  # noqa: E402

COUNTRIES = ["Japan", "China", "Korea", "USA", "Germany", "India", "France", "Italy", "UK", "Russia"]


def read_csv(p):
    p = Path(p)
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pct(n, d):
    return f"{n/d:.1%}" if d else "—"


def stats(rows):
    n = len(rows)
    meas = [r for r in rows if r["class_dns"] != "loading_failure"]
    m = len(meas)
    c = Counter(r["class_dns"] for r in meas)
    return {
        "n": n, "m": m, "loss": pct(n - m, n),
        "aaaa": pct(sum(1 for r in meas if r["home_AAAA"] == "yes"), m),
        "full": pct(c["full"], m), "partial": pct(c["partial"], m), "v4": pct(c["ipv4_only"], m),
        "rfull": pct(sum(1 for r in meas if r["class_reach"] == "full"), m),
        "bfull": pct(sum(1 for r in meas if r.get("class_dns_content") == "full"), m),
        "cfull": pct(sum(1 for r in meas if r["class_dns_fp"] == "full"), m),
        "fnpart": pct(sum(1 for r in meas if r["partial_kind"] == "functional"), m),
        "abu": sum(1 for r in meas if r["aaaa_but_unreachable"] == "yes"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run = Path(args.run_dir)
    name = run.name
    rows = read_csv(REPO_ROOT / "data/processed" / name / "site_classification.csv")
    if not rows:
        sys.exit("run classify.py --targets ... first")
    verdicts = {r["site"]: r["failure_verdict"] for r in read_csv(run / "failure_verdicts.csv")}
    # www 入口站：resources.csv 的 entry_host（每站首行）
    # www 入口站：resources.csv 的 entry_host。该列是后期追加的——早期行没有该列，
    # 后期行多出的字段落在 DictReader 的 restkey(None) 里，取最后一个即 entry_host。
    www_entry = set()
    for r in read_csv(run / "resources.csv"):
        eh = r.get("entry_host") or ((r.get(None) or [""])[-1] if r.get(None) else "")
        if eh and eh != r["site"]:
            www_entry.add(r["site"])

    L = [f"# 10 国日本轮分国家报告 — {name}", "",
         "vantage = jp-conoha（AS58791）；协议 = 首页+5内链，https 入口 + http 补测 + www. 回退；"
         "含递补池补位。分母：损耗/全体，其余/成功站。", ""]

    # 1. 主表
    L += ["## 1. 分国家主表", "",
          "| 国家 | 站数 | 损耗 | 首页AAAA | full | partial | v4only | reach-full | B-full(内容) | C-full(第一方) | 功能性partial | AAAA不可达 | www入口 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    byc = defaultdict(list)
    for r in rows:
        byc[r["country"]].append(r)
    for c in COUNTRIES + ["TOTAL"]:
        sub = rows if c == "TOTAL" else byc[c]
        s = stats(sub)
        ww = sum(1 for r in sub if r["site"] in www_entry)
        L.append(f"| {c} | {s['n']:,} | {s['loss']} | {s['aaaa']} | {s['full']} | {s['partial']} | {s['v4']} | "
                 f"{s['rfull']} | {s['bfull']} | {s['cfull']} | {s['fnpart']} | {s['abu']} | {pct(ww, s['m'])} |")
    L.append("")

    # 2. 失败解剖
    L += ["## 2. 失败解剖（判定阶梯，占该国全部站）", "",
          "| 国家 | 纯失败 | no_address | server_down | browser_only | dead_domain | dns_error |",
          "|---|---|---|---|---|---|---|"]
    for c in COUNTRIES:
        sub = byc[c]
        fails = [r["site"] for r in sub if r["class_dns"] == "loading_failure"]
        vc = Counter(verdicts.get(s, "unverified") for s in fails)
        L.append(f"| {c} | {pct(len(fails), len(sub))} | " + " | ".join(
            pct(vc[k], len(sub)) for k in ["no_address", "server_down", "browser_only_failure",
                                            "dead_domain", "dns_error"]) + " |")
    L.append("")

    # 3. 政府 vs 非政府
    L += ["## 3. 政府站 vs 非政府站（flags 含 government）", "",
          "| 国家 | 政府站数 | 政府 损耗 | 政府 AAAA | 政府 full | 非政府 损耗 | 非政府 AAAA | 非政府 full |",
          "|---|---|---|---|---|---|---|---|"]
    for c in COUNTRIES:
        gov = [r for r in byc[c] if "government" in r.get("flags", "")]
        civ = [r for r in byc[c] if "government" not in r.get("flags", "")]
        g, v = stats(gov), stats(civ)
        L.append(f"| {c} | {len(gov):,} | {g['loss']} | {g['aaaa']} | {g['full']} | {v['loss']} | {v['aaaa']} | {v['full']} |")
    L.append("")

    # 4. 排名分层
    L += ["## 4. 排名分层（crux_country_bucket；排除 +not_in_own_list 与无档位行）", "",
          "| 国家 | ≤1000 AAAA/full | ≤5000 | ≤10000 | ≤50000 |", "|---|---|---|---|---|"]
    for c in COUNTRIES:
        cells = []
        for b in ["1000", "5000", "10000", "50000"]:
            sub = [r for r in byc[c] if has_domestic_bucket(r) and r["crux_country_bucket"] == b]
            s = stats(sub)
            cells.append(f"{s['aaaa']}/{s['full']} (n={s['m']:,})" if s["m"] else "—")
        L.append(f"| {c} | " + " | ".join(cells) + " |")
    L.append("")

    # 5. 敏感性
    cn = byc["China"]
    L += ["## 5. 敏感性检验", "",
          "| 子集 | 站数 | 损耗 | AAAA | full | partial |", "|---|---|---|---|---|---|"]
    for lab, sub in (("China: CrUX 来源(crux+both)", [r for r in cn if r.get("list_source") in ("crux", "both")]),
                     ("China: Chinaz 来源", [r for r in cn if r.get("list_source") == "chinaz"]),
                     ("全体", rows),
                     ("全体 − not_in_own_list 186", [r for r in rows if not is_not_in_own_list(r)])):
        s = stats(sub)
        L.append(f"| {lab} | {s['n']:,} | {s['loss']} | {s['aaaa']} | {s['full']} | {s['partial']} |")
    L.append("")

    out = REPO_ROOT / "results" / name / "country_report.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:16]))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
