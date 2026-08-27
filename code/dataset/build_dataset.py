#!/usr/bin/env python3
"""
Build a 10-country x 100-site dataset for the multi-country partial-IPv6 study.
Sources: CrUX per-country top lists (2026-07) + CrUX global list.
Classification: Level1 ccTLD -> Level2 CrUX target-market concentration -> curated manual dict.
"""
import csv, gzip, sys, collections
import tldextract

COUNTRIES = ["jp","cn","kr","us","de","in","fr","it","gb","ru"]
CNAME = {"jp":"Japan","cn":"China","kr":"Korea","us":"USA","de":"Germany",
         "in":"India","fr":"France","it":"Italy","gb":"UK","ru":"Russia"}
CC_DIR = "/home/claude/crux-top-lists-country/data/country"
GLOBAL_FILE = "/home/claude/crux-top-lists/data/global/current.csv.gz"
MONTH = "202607"
GLOBAL_SPREAD_THRESHOLD = 4   # in >= N of our 10 lists -> treated as global site
TARGET_N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
BACKUP_N = int(sys.argv[2]) if len(sys.argv) > 2 else 30
MAX_BUCKET = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9  # quality cap: only take sites ranked within this bucket
OUT_SUFFIX = f"_{TARGET_N}" if TARGET_N != 100 else ""

# ccTLD suffix -> country (only our 10; .gov/.mil/.edu treated as US-specific)
def cctld_country(suffix):
    if not suffix: return None
    last = suffix.split(".")[-1]
    m = {"jp":"jp","cn":"cn","kr":"kr","de":"de","in":"in","fr":"fr","it":"it",
         "uk":"gb","ru":"ru","us":"us","рф":"ru","xn--p1ai":"ru","su":"ru",
         "gov":"us","mil":"us","edu":"us"}
    return m.get(last)

# pure infrastructure / ad-tech eTLD+1 never counted as "websites"
INFRA = set("""googleapis.com gstatic.com googleusercontent.com googlevideo.com ggpht.com
googletagmanager.com googlesyndication.com doubleclick.net googleadservices.com gvt1.com gvt2.com
google-analytics.com cloudfront.net amazonaws.com akamaized.net akamaihd.net akadns.net
fastly.net fastlylb.net cdn77.org jsdelivr.net unpkg.com windows.net azureedge.net msecnd.net
fbcdn.net twimg.com wp.com wixstatic.com adnxs.com criteo.com criteo.net taboola.com outbrain.com
pubmatic.com rubiconproject.com openx.net smartadserver.com moatads.com scorecardresearch.com
quantserve.com 2mdn.net adsafeprotected.com sharepoint.com cdninstagram.com""".split())

# genuine foreign ccTLDs (not ours, not repurposed-as-generic): a domain under these belongs
# to another country's market -> never assign it to one of our 10 via the concentration rule
FOREIGN_CC = set("""tw hk mo sg my th vn id ph kh mm bn au nz fj ca mx br ar cl pe uy py bo ec ve
cr pa gt do cu es pt nl be at ch li pl cz sk hu ro bg gr rs hr si ba mk al se no dk fi is ie il
tr ua by kz uz kg tj tm az ge am md eg za ng ke gh tz ug ma dz tn sa ae qa kw bh om jo lb ir iq
pk bd lk np af mn""".split())

# google's per-country search mirrors add no information -> exclude
GOOGLE_CC = {"google." + s for s in
    "co.jp cn com.hk co.kr de co.in fr it co.uk ru com.tw es com.br ca com.au nl pl com.mx".split()}

ADULT_KW = ["porn","xvideo","xnxx","xhamster","hentai","javhd","sxyprn","missav","onlyfans",
    "chaturbate","stripchat","bongacams","spankbang","rule34","nhentai","hitomi","madamlive",
    "erome","redgifs","tktube","supjav","avgle","iwara","kemono","coomer","f95zone","e-hentai",
    "exhentai","dlsite","fanza","javmost","jable","njav","av01","xhopen","thisav","heyzo",
    "hqporner","eporner","youporn","redtube","tube8","brazzers","fc2","18comic","hanime",
    "xgroovy","porzo","tnaflix","ok.xxx","adult","escort"]
ADULT_DOMAINS = {"ladies.de","joyclub.de","annunci69.it","imgsrc.ru","donmai.us","theporndude.com"}

# curated manual assignments (Level 3 / known target-market cases)
MANUAL = {}
def M(cc, doms):
    for d in doms.split(): MANUAL[d] = cc
M("cn", """baidu.com qq.com taobao.com tmall.com jd.com weibo.com bilibili.com zhihu.com
    sohu.com 163.com douyin.com xiaohongshu.com alipay.com alibaba.com aliyun.com ctrip.com
    iqiyi.com youku.com csdn.net dingtalk.com weixin.com wechat.com douban.com toutiao.com
    pinduoduo.com dewu.com meituan.com 58.com autohome.com.cn zol.com.cn eastmoney.com
    aliexpress.com temu.com shein.com feishu.cn 36kr.com huawei.com xiaomi.com oppo.com vivo.com
    lingxing.com dianxiaomi.com mabangerp.com""")
M("kr", """naver.com daum.net kakao.com coupang.com tistory.com namu.wiki chosun.com donga.com
    joongang.co.kr hankyung.com mk.co.kr musinsa.com kurly.com baemin.com danawa.com
    inven.co.kr dcinside.com fmkorea.com ruliweb.com clien.net todayhumor.co.kr
    samsung.com lg.com hyundai.com kia.com melon.com genie.co.kr wavve.com watcha.com
    yes24.com aladin.co.kr interpark.com gmarket.co.kr auction.co.kr""")
M("jp", """yahoo.co.jp rakuten.co.jp amazon.co.jp nintendo.com sony.com sony.jp line.me
    mercari.com dmm.com dmm.co.jp pixiv.net niconico.jp nicovideo.jp cookpad.com kakaku.com
    tabelog.com atwiki.jp hatena.ne.jp note.com qiita.com zozo.jp uniqlo.com toyota.jp
    honda.co.jp jalan.net suumo.jp mynavi.jp recruit.co.jp shueisha.co.jp animatetimes.com""")
M("us", """google.com youtube.com facebook.com instagram.com whatsapp.com x.com twitter.com
    reddit.com wikipedia.org amazon.com microsoft.com live.com office.com bing.com msn.com
    apple.com icloud.com netflix.com openai.com chatgpt.com linkedin.com github.com
    stackoverflow.com twitch.tv ebay.com walmart.com paypal.com zoom.us dropbox.com
    cloudflare.com mozilla.org yahoo.com quora.com pinterest.com tumblr.com discord.com
    salesforce.com adobe.com nvidia.com intel.com amd.com espn.com cnn.com nytimes.com
    foxnews.com washingtonpost.com usps.com ups.com fedex.com target.com bestbuy.com
    homedepot.com costco.com craigslist.org zillow.com indeed.com imdb.com fandom.com
    roblox.com epicgames.com steampowered.com steamcommunity.com archive.org duckduckgo.com""")
M("de", """sap.com gmx.net web.de t-online.de dhl.com dhl.de zalando.de otto.de spiegel.de
    bild.de focus.de welt.de zdf.de ard.de zeit.de faz.net sueddeutsche.de ntv.de rtl.de
    check24.de idealo.de chip.de computerbild.de heise.de golem.de mediamarkt.de saturn.de
    rewe.de lidl.de aldi-sued.de db.de bahn.de immobilienscout24.de mobile.de autoscout24.de
    ebay-kleinanzeigen.de kleinanzeigen.de telekom.de vodafone.de o2online.de commerzbank.de
    sparkasse.de dkb.de""")
M("fr", """leboncoin.fr orange.fr free.fr sfr.fr bouyguestelecom.fr lemonde.fr lefigaro.fr
    ouest-france.fr bfmtv.com tf1.fr france.tv franceinfo.fr cdiscount.com fnac.com darty.com
    doctolib.fr ameli.fr impots.gouv.fr laposte.fr sncf-connect.com blablacar.fr leroymerlin.fr
    carrefour.fr auchan.fr intermarche.com credit-agricole.fr bnpparibas.fr societegenerale.fr
    caisse-epargne.fr laredoute.fr veepee.fr vinted.fr deezer.com dailymotion.com allocine.fr
    marmiton.org jeuxvideo.com""")
M("it", """subito.it corriere.it repubblica.it gazzetta.it libero.it virgilio.it poste.it
    tim.it vodafone.it fastweb.it mediaset.it rai.it sky.it ansa.it ilfattoquotidiano.it
    fanpage.it immobiliare.it idealista.it unieuro.it mediaworld.it esselunga.it conad.it
    intesasanpaolo.com unicredit.it agenziaentrate.gov.it inps.it trenitalia.com italo.it
    giallozafferano.it mymovies.it""")
M("in", """flipkart.com hotstar.com jiocinema.com myntra.com paytm.com zomato.com swiggy.com
    indiatimes.com timesofindia.com ndtv.com hindustantimes.com indianexpress.com news18.com
    aajtak.in dainikbhaskar.com jagran.com amarujala.com hdfcbank.com icicibank.com
    onlinesbi.sbi axisbank.com irctc.co.in cricbuzz.com espncricinfo.com shaadi.com naukri.com
    olx.in makemytrip.com goibibo.com redbus.in bookmyshow.com nykaa.com ajio.com meesho.com
    jiomart.com bigbasket.com zerodha.com groww.in moneycontrol.com livemint.com""")
M("gb", """bbc.com theguardian.com sky.com tesco.com ft.com economist.com reuters.com
    dailymail.co.uk dailymail.com rightmove.co.uk autotrader.co.uk argos.co.uk currys.co.uk asda.com
    sainsburys.co.uk morrisons.com boots.com nextdirect.com jdsports.co.uk sportsdirect.com
    ladbible.com unilad.com metro.co.uk mirror.co.uk express.co.uk thesun.co.uk telegraph.co.uk
    independent.co.uk standard.co.uk skysports.com premierleague.com nationalrail.co.uk
    thetrainline.com moneysavingexpert.com gumtree.com zoopla.co.uk deliveroo.co.uk
    justeat.co.uk vinted.co.uk depop.com asos.com boohoo.com barclays.co.uk hsbc.co.uk
    lloydsbank.com natwest.com nationwide.co.uk monzo.com revolut.com wise.com""")
M("ru", """vk.com mail.ru yandex.ru ok.ru avito.ru ozon.ru wildberries.ru dzen.ru rutube.ru
    gosuslugi.ru sberbank.ru sber.ru tinkoff.ru alfabank.ru rbc.ru lenta.ru ria.ru rt.com
    kommersant.ru vedomosti.ru gazeta.ru kp.ru mk.ru iz.ru fontanka.ru kinopoisk.ru ivi.ru
    okko.tv litres.ru hh.ru drom.ru auto.ru cian.ru domclick.ru mts.ru beeline.ru megafon.ru
    t2.ru pochta.ru rzd.ru aviasales.ru litnet.com""")

ext = tldextract.TLDExtract(suffix_list_urls=(), fallback_to_snapshot=True,
                            extra_suffixes=["bank.in", "service.gov.uk"])

def etld1(host):
    e = ext(host)
    if not e.suffix or not e.domain: return None
    return f"{e.domain}.{e.suffix}", e.suffix

def load_list(path):
    """returns dict etld1 -> [best_bucket, suffix, n_origins_top_bucket, n_origins_total]"""
    out = {}
    with gzip.open(path, "rt") as f:
        for row in csv.DictReader(f):
            host = row["origin"].split("//", 1)[-1].split("/")[0].split(":")[0].lower()
            if not host or host.replace(".", "").isdigit(): continue
            r = etld1(host)
            if not r: continue
            dom, suffix = r
            b = int(row["rank"])
            rec = out.get(dom)
            if rec is None:
                out[dom] = [b, suffix, 1 if b == 1000 else 0, 1]
            else:
                if b < rec[0]: rec[0] = b
                if b == 1000: rec[2] += 1
                rec[3] += 1
    return out

print("loading lists...", file=sys.stderr)
country_lists = {c: load_list(f"{CC_DIR}/{c}/{MONTH}.csv.gz") for c in COUNTRIES}
global_list = load_list(GLOBAL_FILE)
for c in COUNTRIES:
    print(f"  {c}: {len(country_lists[c])} domains", file=sys.stderr)

# union of all domains seen in our 10 lists
presence = collections.defaultdict(dict)   # dom -> {cc: bucket}
origin_stats = collections.defaultdict(dict)  # dom -> {cc: (n_top_bucket, n_total)}
suffix_of = {}
for c in COUNTRIES:
    for dom, (b, suf, n1k, ntot) in country_lists[c].items():
        presence[dom][c] = b
        origin_stats[dom][c] = (n1k, ntot)
        suffix_of[dom] = suf

def classify(dom):
    """returns (country_cc or None, method, evidence)"""
    if dom in INFRA or dom in GOOGLE_CC:
        return None, "excluded_infra", ""
    if dom in MANUAL:
        return MANUAL[dom], "manual_curated", "curated dictionary"
    cc = cctld_country(suffix_of.get(dom, ""))
    if cc:
        if cc in ("us",) and suffix_of[dom].split(".")[-1] in ("gov","mil","edu"):
            return "us", "ccTLD", f"US-specific TLD .{suffix_of[dom].split('.')[-1]}"
        return cc, "ccTLD", f".{suffix_of[dom]}"
    if suffix_of.get(dom, "").split(".")[-1] in FOREIGN_CC:
        return None, "excluded_foreign_cctld", ""
    spread = presence[dom]
    n = len(spread)
    if n >= GLOBAL_SPREAD_THRESHOLD:
        return None, "excluded_global", f"appears in {n}/10 country lists, HQ unknown"
    best_cc = min(spread, key=lambda c: (spread[c], c))
    ev = "crux only in: " + ",".join(f"{c}({spread[c]})" for c in sorted(spread))
    return best_cc, "target_market_crux", ev

def flags_for(dom, cc, method):
    fl = []
    if any(k in dom for k in ADULT_KW) or dom in ADULT_DOMAINS: fl.append("adult_suspect")
    if method == "target_market_crux" and len(presence[dom]) >= 3: fl.append("needs_review")
    root = dom.split(".")[0]
    if root in ("amazon","ebay","yahoo","paypal","ikea","mcdonalds","burgerking","uber",
                "booking","spotify","netflix","hm","aliexpress") and cctld_country(suffix_of.get(dom,"")):
        fl.append("cc_variant_of_global")
    if suffix_of.get(dom,"") == "su": fl.append("legacy_su")
    suf = suffix_of.get(dom, "")
    if (suf in ("gov","mil") or suf.startswith("gov.") or suf.endswith((".gov", "nic.in"))
            or dom.endswith((".gov.in",".nic.in",".gouv.fr",".gov.uk",".gov.it",".go.jp",".go.kr",".gov.cn",".gov.ru",".bund.de"))
            or ".gov." in dom or dom in ("gosuslugi.ru","service.gov.uk","www.gov.uk","account.gov.uk","elster.de","impots.gouv.fr","ameli.fr","inps.it","poste.it","japanpost.jp","usps.com")):
        fl.append("government")
    return ";".join(fl)

print("classifying...", file=sys.stderr)
assigned = collections.defaultdict(list)
stats = collections.Counter()
for dom in presence:
    cc, method, ev = classify(dom)
    stats[method] += 1
    if cc is None: continue
    if cc not in COUNTRIES: continue
    own = presence[dom].get(cc)
    if own is None:
        # manual-assigned domain not present in its own country's list (e.g. seen only abroad)
        own = min(presence[dom].values())
        method += "+not_in_own_list"
    gb_ = global_list.get(dom, [2_000_000])[0]
    n1k, ntot = origin_stats[dom].get(cc, (0, 1))
    # sort key: own bucket, then #origins in top bucket (popularity proxy), then global bucket
    assigned[cc].append((own, -n1k, gb_, -ntot, dom, method, ev))

print("\n== candidate pool depth per country (cumulative by bucket) ==", file=sys.stderr)
BUCKETS = [1000, 5000, 10000, 50000, 100000, 500000, 1000000]
depth_stats = {}
for c in COUNTRIES:
    hist = collections.Counter(t[0] for t in assigned[c])
    cum, cums = 0, {}
    for b in BUCKETS:
        cum += hist.get(b, 0); cums[b] = cum
    depth_stats[c] = cums
    print(f"  {CNAME[c]:<8} " + " ".join(f"≤{b//1000}k:{cums[b]}" for b in BUCKETS), file=sys.stderr)

print("selecting top sites...", file=sys.stderr)
rows, backup_rows = [], []
for c in COUNTRIES:
    cand = sorted(t for t in assigned[c] if t[0] <= MAX_BUCKET)
    picked = cand[:TARGET_N]
    backup = cand[TARGET_N:TARGET_N+BACKUP_N]
    for i, (own, n1k, gb_, ntot, dom, method, ev) in enumerate(picked, 1):
        rows.append({"domain": dom, "country": CNAME[c], "in_country_pos": i,
            "crux_country_bucket": own, "crux_global_bucket": gb_ if gb_ < 2_000_000 else "",
            "n_origins_top_bucket": -n1k,
            "classification_method": method, "evidence": ev,
            "flags": flags_for(dom, c, method)})
    for i, (own, n1k, gb_, ntot, dom, method, ev) in enumerate(backup, TARGET_N+1):
        backup_rows.append({"domain": dom, "country": CNAME[c], "in_country_pos": i,
            "crux_country_bucket": own, "crux_global_bucket": gb_ if gb_ < 2_000_000 else "",
            "n_origins_top_bucket": -n1k,
            "classification_method": method, "evidence": ev,
            "flags": flags_for(dom, c, method)})
    print(f"  {CNAME[c]}: {len(picked)} picked, {len(cand)} candidates", file=sys.stderr)

hdr = ["domain","country","in_country_pos","crux_country_bucket","crux_global_bucket",
       "n_origins_top_bucket","classification_method","evidence","flags"]
main_out = "/home/claude/ipv6-dataset/sites_1000.csv" if TARGET_N == 100 \
           else f"/home/claude/ipv6-dataset/sites_10x{TARGET_N}.csv"
with open(main_out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=hdr); w.writeheader(); w.writerows(rows)
with open(f"/home/claude/ipv6-dataset/sites_backup{OUT_SUFFIX}.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=hdr); w.writeheader(); w.writerows(backup_rows)

print("\n== method stats over union of 10 lists ==", file=sys.stderr)
for k,v in stats.most_common(): print(f"  {k}: {v}", file=sys.stderr)
print(f"\nwrote {len(rows)} rows + {len(backup_rows)} backup rows", file=sys.stderr)
