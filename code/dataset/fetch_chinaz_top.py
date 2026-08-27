#!/usr/bin/env python3
"""
Chinaz（站长之家）中国网站排行榜抓取脚本 —— 在你们自己的机器上运行（实验室/家用网络均可）。
用途：为中国样本补齐 CrUX 覆盖不足的部分（CrUX 中国面板有偏，深度只有 ~2万域名）。

来源页面：https://top.chinaz.com/all/  （约 3,400+ 页 × 20 站/页，综合得分 = 百度权重/PR/反链等）
默认抓前 500 页 ≈ 10,000 个站点。请保持默认 1.5s 间隔（礼貌抓取），全程约 15 分钟。
学术使用建议在论文中注明来源与抓取日期；运行前请自行确认该站服务条款允许研究用途抓取。

用法：
    python3 fetch_chinaz_top.py            # 抓 500 页 -> chinaz_top.csv
    python3 fetch_chinaz_top.py 200        # 只抓前 200 页
中断后重跑会自动从已抓到的页数续抓。
"""
import csv, os, re, sys, time
import urllib.request

PAGES = int(sys.argv[1]) if len(sys.argv) > 1 else 500
OUT = "chinaz_top.csv"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

def url_for(page):
    return "https://top.chinaz.com/all/" if page == 1 else f"https://top.chinaz.com/all/index_{page}.html"

def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://top.chinaz.com/"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception as e:
            print(f"  retry {i+1} {url}: {e}", file=sys.stderr); time.sleep(5 * (i + 1))
    return None

# 解析：站名在 rightTxtHead 的 <a>，域名在 <span class="col-gray">domain</span>
RE_ROW = re.compile(
    r'<h3 class="rightTxtHead"><a[^>]*>(?P<name>[^<]*)</a>\s*<span class="col-gray">(?P<domain>[^<]+)</span>',
    re.S)
RE_DOMAIN_FALLBACK = re.compile(r'<span class="col-gray">([a-z0-9.-]+\.[a-z]{2,})</span>', re.I)

done_pages, rows = set(), []
if os.path.exists(OUT):
    with open(OUT, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(r); done_pages.add(int(r["page"]))
    print(f"resuming: {len(rows)} rows, {len(done_pages)} pages already fetched")

rank_base = len(rows)
with open(OUT, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["chinaz_rank", "domain", "name", "page"])
    if rank_base == 0: w.writeheader()
    for page in range(1, PAGES + 1):
        if page in done_pages: continue
        html = fetch(url_for(page))
        if html is None:
            print(f"page {page}: FAILED, skipping", file=sys.stderr); continue
        hits = RE_ROW.findall(html) or [("", d) for d in RE_DOMAIN_FALLBACK.findall(html)]
        if not hits:
            print(f"page {page}: no rows parsed (页面结构可能变了，把该页 HTML 发我看一下)", file=sys.stderr)
        for name, dom in hits:
            rank_base += 1
            dom = dom.strip().lower().removeprefix("www.")
            w.writerow({"chinaz_rank": rank_base, "domain": dom, "name": name.strip(), "page": page})
        f.flush()
        print(f"page {page}: +{len(hits)} (total {rank_base})")
        time.sleep(1.5)
print(f"done -> {OUT}")
