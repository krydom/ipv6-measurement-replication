#!/usr/bin/env python3
"""第三方依赖域名分类（VirusTotal domain categories → 本项目服务大类）。

对齐原论文（作者邮件：IPv4-only 依赖用 VirusTotal 分类）。要点：
- VT 的 categories 挂在 **FQDN** 上（ad.doubleclick.net 有、doubleclick.net 为空）→ 先查 FQDN，
  为空再回退 eTLD+1，再为空标 uncategorized。
- 各厂商标签不统一 → CLASS_RULES 关键词表按优先级归一化（泛化标签不投票）；
  VT 对广告像素主机覆盖不足 → 兜底顺序：VT 具体类 > CURATED 表（基础设施 + 高拖累人工核对）>
  EasyList/EasyPrivacy（`||domain^` 后缀匹配 → ads_tracking）> 主机名 token（sync/rtb/pixel…，
  HOST_TOKENS）> VT other > uncategorized；`source` 列可区分（vt_fqdn/vt_etld1/curated/easylist/
  hosttoken/none），便于单独报告 VT-only 口径以对齐原论文。
- 磁盘缓存（JSONL，每主机一行，含查询时间），幂等可续跑；学术配额 20,000/天，
  429 时自动停下，次日重跑即续。
- 查询顺序：先「partial 站里无 AAAA 的第三方主机」（原论文口径最需要的），按拖累站数降序；
  再其余第三方主机（内容口径 B 需要）。

用法：
  python code/analysis/categorize_deps.py --run-dir <dir> [--run-dir <dir> ...] \\
      [--max-queries 19000] [--concurrency 4]
输出：
  data/processed/vt_cache.jsonl                 原始缓存（host → categories）
  data/processed/dep_categories.csv             host, etld1, vt_class, source, n_vendors, raw
环境：.env 里 VT_API_KEY=...（不入 Git）
"""
import argparse
import asyncio
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import tldextract

REPO_ROOT = Path(__file__).resolve().parents[2]
CACHE = REPO_ROOT / "data/processed/vt_cache.jsonl"
OUT = REPO_ROOT / "data/processed/dep_categories.csv"
_ex = tldextract.TLDExtract(suffix_list_urls=())


def etld1(h):
    r = _ex(h)
    return r.top_domain_under_public_suffix or h


# 厂商标签 → 大类。判定按优先级（越靠前越具体）：任一厂商给出更具体的类即采用，
# 泛化标签（technology / business / internet…）不参与投票——否则 "trackers + 2×information technology"
# 会被多数票判成 other（clarity.ms 实例）。
CLASS_RULES = [
    ("ads_tracking", ["advert", "ads", "tracker", "tracking", "marketing", "affiliate",
                      "ad network", "adware", "ads/analytics"]),
    ("analytics",    ["analytics", "web analytics", "statistics", "measurement"]),
    ("social",       ["social"]),
    ("security",     ["security", "anti-bot", "captcha", "certificate", "bot protection"]),
    ("cdn_hosting",  ["content delivery", "cdn", "hosting", "web hosting", "cloud",
                      "infrastructure", "file sharing", "storage", "content server"]),
    ("media_fonts",  ["fonts", "streaming", "video", "media", "images", "photo"]),
    ("search_portal",["search", "portal"]),
]
GENERIC = ["information technology", "technology", "business", "computers", "internet",
           "computer and internet", "web services", "software", "computersandsoftware"]

# 少量确定性覆盖：VT 常无标签但语义明确的基础设施主机（按主机后缀匹配）
CURATED = {
    "challenges.cloudflare.com": "security",
    "cdn.cloudflare.net": "cdn_hosting", "cloudfront.net": "cdn_hosting",
    "akamaized.net": "cdn_hosting", "akamaihd.net": "cdn_hosting", "edgekey.net": "cdn_hosting",
    "fastly.net": "cdn_hosting", "gstatic.com": "cdn_hosting", "googleapis.com": "cdn_hosting",
    "fonts.googleapis.com": "media_fonts", "fonts.gstatic.com": "media_fonts",
    "google-analytics.com": "analytics", "googletagmanager.com": "analytics",
    "doubleclick.net": "ads_tracking", "googlesyndication.com": "ads_tracking",
    "googleadservices.com": "ads_tracking",
    # 2026-09-15 追加：VT/EasyList 均无结果、但拖累 partial 站最多的主机（按 drag_sites 逐个核对）
    "klaviyo.com": "ads_tracking",          # 邮件营销自动化（表单/追踪脚本）
    "inmobi.com": "ads_tracking", "liftdsp.com": "ads_tracking",
    "chocolateplatform.com": "ads_tracking", "krushmedia.com": "ads_tracking",
    "zi-scripts.com": "ads_tracking",       # ZoomInfo 访客识别
    "applovin.com": "ads_tracking", "moloco.com": "ads_tracking", "cmcd1.com": "ads_tracking",
    "smartadhi.com": "ads_tracking", "shb-sync.com": "ads_tracking", "copper6.com": "ads_tracking",
    "anyrtb.com": "ads_tracking", "iqzonertb.live": "ads_tracking", "pubeasy.io": "ads_tracking",
    "startappnetwork.com": "ads_tracking", "serv.ds.kakao.com": "ads_tracking",
    "disqus.com": "social", "spot.im": "social", "sharethis.com": "social",
    "vimeo.com": "media_fonts", "vimeocdn.com": "media_fonts",
    "s.w.org": "cdn_hosting", "wp.com": "cdn_hosting",
    "parsely.com": "analytics",
    "trustpilot.com": "other", "intercom.io": "other", "qualified.com": "other",   # 评价/客服/聊天挂件
    "privacymanager.io": "other",           # 同意管理（CMP）
    "quora.com": "ads_tracking", "chimpstatic.com": "ads_tracking",      # Quora 像素 / Mailchimp
    "mountain.com": "ads_tracking", "getpublica.com": "ads_tracking",
    "hsforms.net": "ads_tracking", "hscollectedforms.net": "ads_tracking",   # HubSpot 表单/追踪
    "fluctssp.smt.docomo.ne.jp": "ads_tracking",
    "hcaptcha.com": "security",
    "consentmanager.net": "other", "cookie-script.com": "other",         # CMP
    "bazaarvoice.com": "other", "trustedshops.com": "other", "yotpoapi.com": "other",   # 评价挂件
    "ip-api.com": "other", "mapbox.com": "other",
    "sanity.io": "cdn_hosting",
}

# 主机名 token 兜底（只用于 VT / CURATED / EasyList 都无结果的主机）：广告技术栈里
# cookie-sync / RTB / 像素 / 统计主机的命名高度规范。只取最左侧各标签（含 '-' 切分）的**整词**匹配，
# 不做子串匹配；source=hosttoken，报告时可单独剔除。
HOST_TOKENS = {
    "ads_tracking": {"sync", "csync", "usync", "usersync", "idsync", "cookiesync", "cm", "ssp", "dsp", "rtb",
                     "openrtb", "prebid", "bid", "bids", "bidder", "pixel", "pixels", "beacon",
                     "track", "tracker", "tracking", "trk", "ads", "ad", "adserver", "adserv",
                     "adsrv", "adx", "adtech", "banner", "banners", "retarget", "retargeting",
                     "affiliate"},
    "analytics":    {"analytics", "stats", "metrics", "collect", "telemetry"},
}


def host_token_class(host):
    """按 eTLD+1 左侧标签的整词 token 判类；无命中返回 None。"""
    parent = etld1(host)
    left = host[:-len(parent)].rstrip(".") if host.endswith(parent) and host != parent else ""
    if not left:
        return None
    tokens = {t for label in left.split(".") for t in label.split("-") if t}
    for cls, toks in HOST_TOKENS.items():
        if tokens & toks:
            return cls
    return None


def normalize(categories):
    """{vendor: label} → (大类, 具体票数)。优先级判定；全为泛化/无标签 → other/uncategorized。"""
    hits = Counter()
    for label in categories.values():
        low = str(label).lower().strip()
        if any(low == g or low.startswith(g) for g in GENERIC):
            continue
        for cls, kws in CLASS_RULES:
            if any(k in low for k in kws):
                hits[cls] += 1
                break
    if not categories:
        return "uncategorized", 0
    if not hits:
        return "other", 0
    for cls, _ in CLASS_RULES:            # 按优先级取第一个命中的类
        if hits[cls]:
            return cls, hits[cls]
    return "other", 0


_EASY = None
def easylist_domains():
    """EasyList + EasyPrivacy 中的 ||domain^ 规则 → 域名集合（按主机后缀匹配用）。"""
    global _EASY
    if _EASY is None:
        import re
        _EASY = set()
        for d in sorted((REPO_ROOT / "data/external").glob("easylist-*")):
            for fn in ("easylist.txt", "easyprivacy.txt"):
                fp = d / fn
                if fp.exists():
                    for line in fp.read_text(encoding="utf-8", errors="ignore").splitlines():
                        m = re.match(r"^\|\|([a-z0-9.-]+)\^", line)
                        if m:
                            _EASY.add(m.group(1))
    return _EASY


def suffix_lookup(host, table):
    """按主机后缀逐级匹配（a.b.c.com → a.b.c.com, b.c.com, c.com）。"""
    parts = host.split(".")
    for i in range(len(parts) - 1):
        cand = ".".join(parts[i:])
        if cand in table:
            return cand
    return None


def classify_host(host, rec):
    """综合判定：VT 具体类 > curated > EasyList(ads_tracking) > 主机名 token > VT other > uncategorized。
    返回 (class, source)。"""
    vt_cls, _ = normalize(rec["categories"]) if rec and rec.get("status") == 200 else ("uncategorized", 0)
    if vt_cls not in ("uncategorized", "other"):
        return vt_cls, "vt_" + rec.get("source", "fqdn")
    cur = suffix_lookup(host, CURATED)
    if cur:
        return CURATED[cur], "curated"
    if suffix_lookup(host, easylist_domains()):
        return "ads_tracking", "easylist"
    tok = host_token_class(host)
    if tok:
        return tok, "hosttoken"
    if vt_cls == "other":
        return "other", "vt_" + rec.get("source", "fqdn")
    return "uncategorized", "none"


def load_env_key():
    for line in (REPO_ROOT / ".env").read_text().splitlines():
        if line.startswith("VT_API_KEY="):
            return line.split("=", 1)[1].strip()
    sys.exit("VT_API_KEY not found in .env")


def read_csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def collect_hosts(run_dirs):
    """返回 [(host, priority_score)]：partial 站 IPv4-only 第三方主机优先，按拖累站数降序。"""
    drag = Counter()          # host -> partial 站数（无 AAAA 时）
    all_third = set()
    for rd in run_dirs:
        cls_path = REPO_ROOT / "data/processed" / Path(rd).name / "site_classification.csv"
        cls = {r["site"]: r["class_dns"] for r in read_csv(cls_path)} if cls_path.exists() else {}
        seen_pairs = set()
        for r in read_csv(Path(rd) / "resources.csv"):
            if r["first_party"] != "no":
                continue
            h = r["resource_domain"]
            all_third.add(h)
            if not r["resource_AAAA"] and cls.get(r["site"]) == "partial":
                if (r["site"], h) not in seen_pairs:
                    seen_pairs.add((r["site"], h))
                    drag[h] += 1
    ordered = sorted(all_third, key=lambda h: (-drag[h], h))
    return [(h, drag[h]) for h in ordered]


def load_cache():
    cache = {}
    if CACHE.exists():
        for line in CACHE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                cache[d["host"]] = d
    return cache


async def vt_get(session, key, host):
    import urllib.request, urllib.error
    def _do():
        req = urllib.request.Request(
            f"https://www.virustotal.com/api/v3/domains/{host}",
            headers={"x-apikey": key, "User-Agent": "ipv6-measurement-research"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, None
        except Exception:
            return -1, None
    return await asyncio.get_running_loop().run_in_executor(None, _do)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", action="append", required=True)
    ap.add_argument("--max-queries", type=int, default=19000, help="本次最多发起的查询数")
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--only-drag", action="store_true",
                    help="只查 partial 站里的 IPv4-only 第三方主机（原论文口径）")
    args = ap.parse_args()
    key = load_env_key()

    # 附加 run 目录：data/processed/vt_run_dirs.txt（每行一个目录；让长期运行的每日循环
    # 无需重启即可纳入新测量轮）
    run_dirs = list(args.run_dir)
    extra = REPO_ROOT / "data/processed/vt_run_dirs.txt"
    if extra.exists():
        for line in extra.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and line not in run_dirs:
                run_dirs.append(line)
    print("run dirs:", [Path(d).name for d in run_dirs], flush=True)
    hosts = collect_hosts(run_dirs)
    if args.only_drag:
        hosts = [(h, d) for h, d in hosts if d > 0]
    cache = load_cache()
    todo = [h for h, _ in hosts if h not in cache]
    print(f"third-party hosts={len(hosts):,} cached={len(hosts)-len(todo):,} todo={len(todo):,} "
          f"(this run ≤ {args.max_queries:,})", flush=True)
    todo = todo[: args.max_queries]

    sem = asyncio.Semaphore(args.concurrency)
    stop = {"quota": False}
    n_done = 0
    cache_f = open(CACHE, "a", encoding="utf-8")

    async def worker(host):
        nonlocal n_done
        if stop["quota"]:
            return
        async with sem:
            if stop["quota"]:
                return
            status, data = await vt_get(None, key, host)
            if status == 429:
                stop["quota"] = True
                print("!! quota exhausted (429) — resume tomorrow", flush=True)
                return
            cats = (data or {}).get("data", {}).get("attributes", {}).get("categories", {}) \
                if status == 200 else {}
            source = "fqdn"
            if status == 200 and not cats:
                parent = etld1(host)
                if parent != host:
                    if parent in cache and cache[parent].get("status") == 200:
                        cats = cache[parent]["categories"]
                    else:
                        st2, d2 = await vt_get(None, key, parent)
                        if st2 == 429:
                            stop["quota"] = True
                            return
                        cats = (d2 or {}).get("data", {}).get("attributes", {}).get("categories", {}) \
                            if st2 == 200 else {}
                        rec = {"host": parent, "status": st2, "categories": cats,
                               "source": "fqdn", "queried_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                        cache[parent] = rec
                        cache_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    source = "etld1" if cats else "none"
                else:
                    source = "none"
            elif status != 200:
                source = f"http_{status}"
            rec = {"host": host, "status": status, "categories": cats, "source": source,
                   "queried_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            cache[host] = rec
            cache_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n_done += 1
            if n_done % 500 == 0:
                cache_f.flush()
                print(f"  {n_done:,}/{len(todo):,}", flush=True)

    await asyncio.gather(*(worker(h) for h in todo))
    cache_f.close()

    # 输出归一化表（VT 具体类 > curated > EasyList > VT other > uncategorized）
    dist = Counter()
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["host", "etld1", "vt_class", "source", "vt_n_vendors", "drag_sites", "raw"])
        for h, d in hosts:
            rec = cache.get(h)
            if rec is None:
                continue
            cls, src = classify_host(h, rec)
            dist[cls] += 1
            w.writerow([h, etld1(h), cls, src,
                        len(rec["categories"]) if rec.get("status") == 200 else 0,
                        d, json.dumps(rec["categories"], ensure_ascii=False)])
    covered = [h for h, _ in hosts if h in cache]
    print(f"queried this run: {n_done:,}; total covered: {len(covered):,}/{len(hosts):,}")
    print("class distribution (covered hosts):", dict(dist.most_common()))
    print(f"-> {OUT}")


if __name__ == "__main__":
    asyncio.run(main())
