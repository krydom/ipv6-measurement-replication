#!/usr/bin/env python3
"""用户侧 IPv6 采用率：从公开来源抓取并落成紧凑 CSV（供 supply_demand.py 使用）。

来源（三个，互为交叉验证；每国取三源中位数、报告极差）：
  1. APNIC Labs v6economy 时间序列 JSON
       https://data1.labs.apnic.net/v6stats/v6economy/<CC>.json
     （广告测量；含 raw 与 10/30/60/90 日平滑；写出最近 --days 天）
  2. Google IPv6 Statistics 分国家 "Native IPv6 %"
       https://www.google.com/intl/en_ALL/ipv6/statistics/data/worldmap.js
     （JS 数据文件，文件头有 "as of" 日期）
  3. Cloudflare Radar 各国 IPv6 请求占比（人类 HTTP 请求口径，28 天）
       页面同源接口 radar.cloudflare.com/charts/IpVersionXY/fetch?dateRange=28d&location=<cc>&botClass=LIKELY_HUMAN
       受 bot 挑战保护（curl 403），需在浏览器页面上下文 fetch 后手工落盘（见 SOURCE.md）；
       有 CF_RADAR_TOKEN 环境变量时改走官方 API，否则**不覆盖**已记录的 cloudflare_radar.csv。

输出目录（默认 data/external/user-side-ipv6-<今日>/）：
  raw/<CC>.json           APNIC 原始（~4MB/国，.gitignore 排除）
  apnic_v6economy_daily.csv   date,cc,raw_seen,raw_capable_pc,raw_preferred_pc,capable_pc_30d,preferred_pc_30d
  google_per_country.csv      cc,name,native_ipv6_pct,as_of
  cloudflare_radar.csv        cc,ipv6_pct,date_range,as_of,method   （API 或手工）
用法：
  .venv/bin/python code/analysis/fetch_user_side_ipv6.py [--out data/external/user-side-ipv6-20260921] [--days 400]
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CC = {"JP": "Japan", "CN": "China", "KR": "Korea", "US": "USA", "DE": "Germany",
      "IN": "India", "FR": "France", "IT": "Italy", "GB": "UK", "RU": "Russia"}
UA = "Mozilla/5.0 (research; ipv6-measurement-replication; krydom@g.ecc.u-tokyo.ac.jp)"
APNIC_URL = "https://data1.labs.apnic.net/v6stats/v6economy/{cc}.json"
GOOGLE_URL = "https://www.google.com/intl/en_ALL/ipv6/statistics/data/worldmap.js"
RADAR_URL = "https://api.cloudflare.com/client/v4/radar/http/summary/ip_version?location={cc}&dateRange=28d"


def fetch(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def apnic(out, days):
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    rows = []
    for cc in CC:
        p = raw / f"{cc}.json"
        if not p.exists():
            p.write_bytes(fetch(APNIC_URL.format(cc=cc)))
        data = json.loads(p.read_text())["data"]
        for rec in data[-days:]:
            rows.append({
                "date": rec["date"], "cc": cc,
                "raw_seen": int(rec["raw"]["seen"]),
                "raw_capable_pc": f"{rec['raw']['capable_pc']:.2f}",
                "raw_preferred_pc": f"{rec['raw']['preferred_pc']:.2f}",
                "capable_pc_30d": f"{rec['30']['capable_pc']:.2f}",
                "preferred_pc_30d": f"{rec['30']['preferred_pc']:.2f}",
            })
        print(f"APNIC {cc}: {data[0]['date']}..{data[-1]['date']} n={len(data)} "
              f"latest raw capable {data[-1]['raw']['capable_pc']:.2f}% seen={data[-1]['raw']['seen']:.0f}",
              file=sys.stderr)
    with open(out / "apnic_v6economy_daily.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)


def google(out):
    js = fetch(GOOGLE_URL).decode()
    m = re.search(r"as of (\d{4}-\d{2}-\d{2})", js)
    as_of = m.group(1) if m else ""
    rows = []
    for cc, name, pct in re.findall(r'\["([A-Z]{2})", "([^"]*)", ([0-9.]+)', js):
        if cc in CC:
            rows.append({"cc": cc, "name": name, "native_ipv6_pct": pct, "as_of": as_of})
    rows.sort(key=lambda r: list(CC).index(r["cc"]))
    with open(out / "google_per_country.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["cc", "name", "native_ipv6_pct", "as_of"])
        w.writeheader(); w.writerows(rows)
    print(f"Google: as of {as_of}, {len(rows)} countries", file=sys.stderr)


def radar(out):
    token = os.environ.get("CF_RADAR_TOKEN")
    p = out / "cloudflare_radar.csv"
    if not token:
        print(f"Cloudflare Radar: no CF_RADAR_TOKEN; keeping {'existing' if p.exists() else 'NO'} manual file", file=sys.stderr)
        return
    rows = []
    today = dt.date.today().isoformat()
    for cc in CC:
        j = json.loads(fetch(RADAR_URL.format(cc=cc), {"Authorization": f"Bearer {token}"}))
        s = j["result"]["summary_0"]
        dr = j["result"]["meta"]["dateRange"][0]
        rows.append({"cc": cc, "ipv6_pct": s["IPv6"], "date_range": f"{dr['startTime'][:10]}..{dr['endTime'][:10]}",
                     "as_of": today, "method": "api radar/http/summary/ip_version dateRange=28d"})
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["cc", "ipv6_pct", "date_range", "as_of", "method"])
        w.writeheader(); w.writerows(rows)
    print(f"Cloudflare Radar: {len(rows)} countries via API", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPO_ROOT / f"data/external/user-side-ipv6-{dt.date.today():%Y%m%d}"))
    ap.add_argument("--days", type=int, default=400)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / ".gitignore").write_text("raw/\n")
    apnic(out, a.days)
    google(out)
    radar(out)


if __name__ == "__main__":
    main()
