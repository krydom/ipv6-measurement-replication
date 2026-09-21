#!/usr/bin/env python3
"""测量引擎：加载首页 → 记录全部请求 → A/AAAA 解析 → IPv6 连通测试 → 每资源一行 CSV。

设计依据 CLAUDE.md §5.2。便携套件：同一份代码在日本 VPS 与各国本地 vantage 上运行。

用法：
    python code/measurement/measure.py --targets <sites.csv> --vantage jp-conoha \\
        [--concurrency 10] [--limit N] [--out-dir DIR] [--redo-failures]

- 输出目录默认 data/raw/YYYY-MM-DD_<vantage>_<targets名>/（resources.csv、failures.csv、
  meta.json）。跨天的长跑用 --out-dir 固定目录。
- 断点续跑：重复运行会跳过已出结果的站点；--redo-failures 把上一轮失败站重测一遍
  （旧 failures.csv 存档为 failures.attemptN.csv）。
- 无 IPv6 的环境自动降级：*_ipv6_reachable 列输出 no_v6_vantage。
- DNS 用固定 resolver（--resolver，默认 8.8.8.8）并记入 meta.json；
  解析与连通结果做全局缓存（仅本次运行、本 vantage 内，绝不跨 vantage 复用）。
- 浏览器每 --browser-restart 站整体重启一次，防止 Chromium 长跑内存泄漏。
"""
import argparse
import asyncio
import csv
import json
import re
import socket
import ssl
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import dns.asyncresolver
import dns.exception
import tldextract
from playwright.async_api import async_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]

RESOURCE_COLUMNS = [
    "site", "country", "in_country_pos", "vantage", "timestamp",
    "final_url", "main_status",
    "initial_A", "initial_AAAA", "initial_ipv6_reachable",
    "resource_domain", "resource_type", "resource_A", "resource_AAAA",
    "resource_ipv6_reachable", "first_party", "http_status", "resource_url",
    "source_page", "entry_host", "load_error", "page_text_len",
]
# load_error：该主机首个请求若未拿到响应（Playwright requestfailed），记 Chromium 错误码
#   （net::ERR_ADDRESS_UNREACHABLE 等）；IPv6-only 实验里 = 「A-only 主机实际加载失败」的直接证据。
# page_text_len：首页 load 后 document.body.innerText 长度（可见内容量的粗代理，跨 vantage 对比用）。
FAILURE_COLUMNS = ["site", "country", "in_country_pos", "vantage", "timestamp",
                   "failure_reason", "failure_detail"]

PAGE_TIMEOUT_MS = 30_000
NETWORKIDLE_TIMEOUT_MS = 10_000
SITE_HARD_TIMEOUT = 150          # 整站兜底墙钟（页面 + DNS + 连通测试）
DNS_TIMEOUT = 5.0
V6_CONNECT_TIMEOUT = 10.0

# Playwright/Chromium 错误信息 → 失败分类（对齐原论文 failure_reason 风格）
FAILURE_PATTERNS = [
    (r"ERR_NAME_NOT_RESOLVED", "dns_not_found"),
    (r"ERR_CONNECTION_REFUSED", "connection_refused"),
    (r"ERR_CONNECTION_TIMED_OUT|ERR_TIMED_OUT", "connection_timeout"),
    (r"ERR_CONNECTION_RESET", "connection_reset"),
    (r"ERR_CONNECTION_CLOSED", "connection_closed"),
    (r"ERR_SSL_|ERR_CERT_|ERR_BAD_SSL", "tls_error"),
    (r"ERR_HTTP2_|ERR_QUIC_", "protocol_error"),
    (r"ERR_TOO_MANY_REDIRECTS", "too_many_redirects"),
    (r"ERR_EMPTY_RESPONSE|ERR_INVALID_RESPONSE", "empty_response"),
    (r"ERR_ADDRESS_UNREACHABLE|ERR_NETWORK", "network_unreachable"),
    (r"ERR_ABORTED", "aborted"),
    (r"Timeout \d+ms exceeded", "page_timeout"),
]

# eTLD+1 提取：用 tldextract 自带的 PSL 快照，禁止运行时联网更新（可复现性）
_extract = tldextract.TLDExtract(suffix_list_urls=())


def etld1(hostname):
    e = _extract(hostname)
    return e.top_domain_under_public_suffix or hostname


def classify_failure(message):
    for pat, label in FAILURE_PATTERNS:
        if re.search(pat, message):
            return label
    return "other"


class Prober:
    """DNS 解析与 IPv6 连通测试，带全局缓存（单 vantage、单次运行内）。"""

    def __init__(self, resolver_ip, vantage_has_v6):
        self.resolver = dns.asyncresolver.Resolver(configure=False)
        self.resolver.nameservers = [resolver_ip]
        self.resolver.lifetime = DNS_TIMEOUT
        self.vantage_has_v6 = vantage_has_v6
        self._dns_cache = {}      # hostname -> (A列表, AAAA列表)
        self._v6_cache = {}       # hostname -> "yes"/"no"/"no_v6_vantage"/""
        self._dns_sem = asyncio.Semaphore(30)
        self._v6_sem = asyncio.Semaphore(30)
        self._locks = {}

    def _lock_for(self, key):
        if key not in self._locks:
            self._locks[key] = asyncio.Lock()
        return self._locks[key]

    async def resolve(self, hostname):
        async with self._lock_for(("dns", hostname)):
            if hostname in self._dns_cache:
                return self._dns_cache[hostname]
            a_recs, aaaa_recs = [], []
            async with self._dns_sem:
                for rtype, dest in (("A", a_recs), ("AAAA", aaaa_recs)):
                    try:
                        ans = await self.resolver.resolve(hostname, rtype)
                        dest.extend(sorted(r.to_text() for r in ans))
                    except (dns.exception.DNSException, OSError):
                        pass
            self._dns_cache[hostname] = (a_recs, aaaa_recs)
            return a_recs, aaaa_recs

    async def v6_reachable(self, hostname):
        """对有 AAAA 的域名做 IPv6 TCP:443 + TLS(SNI) 握手。返回 yes/no/no_v6_vantage/''。"""
        async with self._lock_for(("v6", hostname)):
            if hostname in self._v6_cache:
                return self._v6_cache[hostname]
            _, aaaa = await self.resolve(hostname)
            if not aaaa:
                result = ""                      # 无 AAAA：不适用
            elif not self.vantage_has_v6:
                result = "no_v6_vantage"         # 本 vantage 无 IPv6：降级
            else:
                result = "no"
                async with self._v6_sem:
                    for addr in aaaa[:3]:        # 最多试 3 个地址，任一成功即 yes
                        if await self._try_tls6(hostname, addr):
                            result = "yes"
                            break
            self._v6_cache[hostname] = result
            return result

    async def _try_tls6(self, hostname, addr):
        def _connect():
            ctx = ssl.create_default_context()
            # 判定的是「IPv6 上能否建立 TLS」，证书有效性单独属于内容层问题
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            with socket.socket(socket.AF_INET6, socket.SOCK_STREAM) as s:
                s.settimeout(V6_CONNECT_TIMEOUT)
                s.connect((addr, 443))
                with ctx.wrap_socket(s, server_hostname=hostname):
                    return True
        try:
            return await asyncio.wait_for(
                asyncio.get_running_loop().run_in_executor(None, _connect),
                V6_CONNECT_TIMEOUT + 2)
        except Exception:
            return False

    def cache_stats(self):
        return {"dns_cache": len(self._dns_cache), "v6_cache": len(self._v6_cache)}


def pick_links(hrefs, site_e1, final_url, n, seed):
    """从页面锚链接中确定性抽取 n 个站内链接（同 eTLD+1，去重，种子可复现）。"""
    import random
    seen, cands = set(), []
    for href in hrefs:
        if not href.startswith(("http://", "https://")):
            continue
        try:
            host = href.split("/", 3)[2].split(":")[0].lower().strip(".")
        except IndexError:
            continue
        url = href.split("#")[0]
        if (etld1(host) == site_e1 and url not in seen
                and url.rstrip("/") != final_url.rstrip("/")):
            seen.add(url)
            cands.append(url)
    if len(cands) <= n:
        return cands
    return random.Random(seed).sample(cands, n)


async def measure_site(browser, prober, row, vantage, n_links=0, scheme="https",
                       www_fallback=False):
    """加载首页（可选：再访问 n_links 个站内链接），返回 (resource_rows, failure_row或None)。"""
    site = row["domain"]
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    requests = []                                # (url, resource_type, status, source_page, load_error)
    tag = {"cur": "home"}
    final_url, main_status, failure_msg = "", "", None
    page_text_len = ""
    context = await browser.new_context(ignore_https_errors=True)

    def hook(pg):
        pg.on("response", lambda resp: requests.append(
            (resp.url, resp.request.resource_type, resp.status, tag["cur"], "")))
        pg.on("requestfailed", lambda req: requests.append(
            (req.url, req.resource_type, "", tag["cur"],
             (req.failure or "")[:80] if isinstance(req.failure, str) else str(req.failure or "")[:80])))

    page = await context.new_page()
    hook(page)
    entry_host = site
    try:
        try:
            resp = await page.goto(f"{scheme}://{site}/", timeout=PAGE_TIMEOUT_MS,
                                   wait_until="load")
        except Exception as exc0:
            # www. 回退：apex 无地址记录（ERR_NAME_NOT_RESOLVED）且未以 www. 开头时，
            # 改用 www.{site}（CrUX 榜单的 origin 本就多为 www.）。记录 entry_host 以便区分。
            if (www_fallback and "ERR_NAME_NOT_RESOLVED" in str(exc0)
                    and not site.startswith("www.")):
                entry_host = "www." + site
                # 首次失败后的 page 停在 chrome-error 状态，再导航会被打断 → 换一张新 page
                await page.close()
                page = await context.new_page()
                hook(page)
                resp = await page.goto(f"{scheme}://{entry_host}/",
                                       timeout=PAGE_TIMEOUT_MS, wait_until="load")
            else:
                raise
        final_url = page.url
        main_status = resp.status if resp else ""
        try:  # networkidle 尽力等待；超时不视为站点失败
            await page.wait_for_load_state("networkidle",
                                           timeout=NETWORKIDLE_TIMEOUT_MS)
        except Exception:
            pass
        try:
            page_text_len = await page.evaluate(
                "() => (document.body && document.body.innerText || '').length")
        except Exception:
            page_text_len = ""
        if n_links > 0:                          # 原论文协议：首页 + n 个站内链接
            try:
                hrefs = await page.eval_on_selector_all(
                    "a[href]", "els => els.map(e => e.href)")
            except Exception:
                hrefs = []
            links = pick_links(hrefs, etld1(site), final_url, n_links, seed=site)
            for i, url in enumerate(links, 1):
                tag["cur"] = f"link{i}"
                try:
                    await page.goto(url, timeout=PAGE_TIMEOUT_MS, wait_until="load")
                except Exception:
                    pass                         # 单个内链失败不影响站点
    except Exception as exc:
        failure_msg = str(exc).splitlines()[0][:300] if str(exc) else type(exc).__name__
    finally:
        await context.close()

    base = {"site": site, "country": row.get("country", ""),
            "in_country_pos": row.get("in_country_pos", ""),
            "vantage": vantage, "timestamp": ts}
    failure = None
    if failure_msg is not None:
        failure = {**base, "failure_reason": classify_failure(failure_msg),
                   "failure_detail": failure_msg}
    # 主文档从未得到响应（只有 requestfailed 事件）= 加载失败：不写资源行，只写失败行
    if failure and not any(status for _u, _t, status, _s, _e in requests):
        return [], failure

    site_e1 = etld1(site)
    init_a, init_aaaa = await prober.resolve(site)
    init_v6 = await prober.v6_reachable(site)

    # hostname 去重：每个 hostname 记一行（保留首次出现的 URL/状态/类型；
    # source_page = 首次出现的页面，home 在前 → "home" 即「首页就出现过」）。
    # 同一主机既有失败又有响应时以响应为准（失败常是被取消的重复请求）。
    seen, rows_out = {}, []
    for url, rtype, status, src, err in requests:
        if not url.startswith(("http://", "https://")):
            continue                             # data:/blob: 等无主机名
        try:
            host = url.split("/", 3)[2].split(":")[0].lower().strip(".")
        except IndexError:
            continue
        if not host:
            continue
        if host not in seen or (seen[host][4] and not err):
            seen[host] = (url, rtype, status, src, err)
    for host, (url, rtype, status, src, err) in seen.items():
        a, aaaa = await prober.resolve(host)
        v6 = await prober.v6_reachable(host)
        rows_out.append({**base,
            "final_url": final_url[:500], "main_status": main_status,
            "initial_A": ";".join(init_a), "initial_AAAA": ";".join(init_aaaa),
            "initial_ipv6_reachable": init_v6,
            "resource_domain": host, "resource_type": rtype,
            "resource_A": ";".join(a), "resource_AAAA": ";".join(aaaa),
            "resource_ipv6_reachable": v6,
            "first_party": "yes" if etld1(host) == site_e1 else "no",
            "http_status": status, "resource_url": url[:500],
            "source_page": src, "entry_host": entry_host,
            "load_error": err, "page_text_len": page_text_len})
    return rows_out, failure


async def detect_vantage_v6():
    def _probe():
        try:
            with socket.create_connection(("2001:4860:4860::8888", 53), timeout=5):
                return True
        except OSError:
            return False
    return await asyncio.get_running_loop().run_in_executor(None, _probe)


async def detect_vantage_v4():
    def _probe():
        try:
            with socket.create_connection(("8.8.8.8", 53), timeout=5):
                return True
        except OSError:
            return False
    return await asyncio.get_running_loop().run_in_executor(None, _probe)


def detect_public_ips():
    """best-effort 记录出口地址（curl 可用时）。失败返回空串，不阻塞测量。"""
    out = {}
    for fam, flag in (("ipv4", "-4"), ("ipv6", "-6")):
        try:
            r = subprocess.run(["curl", flag, "-s", "--max-time", "8",
                                "https://api64.ipify.org"],
                               capture_output=True, text=True, timeout=12)
            out[fam] = r.stdout.strip() if r.returncode == 0 else ""
        except Exception:
            out[fam] = ""
    return out


def git_commit():
    try:
        return subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def load_done_sites(out_dir, redo_failures):
    """返回可跳过的站点集合。--redo-failures 时把旧 failures.csv 存档并重测其中站点。"""
    done = set()
    res = out_dir / "resources.csv"
    if res.exists():
        with open(res, newline="", encoding="utf-8") as fh:
            done.update(r["site"] for r in csv.DictReader(fh))
    fail = out_dir / "failures.csv"
    if fail.exists():
        if redo_failures:
            n = 1
            while (out_dir / f"failures.attempt{n}.csv").exists():
                n += 1
            fail.rename(out_dir / f"failures.attempt{n}.csv")
        else:
            with open(fail, newline="", encoding="utf-8") as fh:
                done.update(r["site"] for r in csv.DictReader(fh))
    return done


def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i + n]


async def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--targets", required=True, action="append",
                    help="目标 CSV（需含 domain 列）；可重复给出（递补后 redo 时主清单+递补清单一起传）")
    ap.add_argument("--vantage", required=True, help="观测点标识，如 jp-conoha / cn-home")
    ap.add_argument("--concurrency", type=int, default=10)
    ap.add_argument("--limit", type=int, default=0, help="只测前 N 站（调试用）")
    ap.add_argument("--resolver", default="8.8.8.8")
    ap.add_argument("--out-root", default=str(REPO_ROOT / "data/raw"))
    ap.add_argument("--out-dir", default="", help="显式输出目录（跨天长跑/重测时用）")
    ap.add_argument("--redo-failures", action="store_true",
                    help="重测上一轮的失败站点（旧 failures.csv 自动存档）")
    ap.add_argument("--browser-restart", type=int, default=100,
                    help="每 N 站整体重启一次浏览器（防内存泄漏）")
    ap.add_argument("--links", type=int, default=0,
                    help="首页之外再访问 N 个站内链接（原论文协议 N=5；0=仅首页）")
    ap.add_argument("--www-fallback", action="store_true",
                    help="apex 无地址记录时改试 www.{domain}（CrUX 数据集用；Tranco 复现轮不用）")
    ap.add_argument("--ipv6-only", action="store_true",
                    help="IPv6-only 客户端实验：要求本进程的 IPv4 出口已被阻断（scripts/setup_ipv6only.sh，"
                         "以 `sudo -n -g v6only ...` 运行），启动时自检；resolver 未指定时改用 2001:4860:4860::8888")
    ap.add_argument("--scheme", choices=["https", "http"], default="https",
                    help="入口 URL 协议。原论文（OpenWPM）用 http:// 入口并跟随重定向；"
                         "本项目默认 https://，对失败站用 --scheme http --redo-failures 补测以对齐")
    args = ap.parse_args()

    targets_path = Path(args.targets[0])
    targets, seen_dom = [], set()
    for tp in args.targets:
        with open(tp, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["domain"] not in seen_dom:
                    seen_dom.add(r["domain"])
                    targets.append(r)
    if args.limit:
        targets = targets[: args.limit]

    if args.out_dir:
        out_dir = Path(args.out_dir)
    else:
        date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        out_dir = Path(args.out_root) / f"{date}_{args.vantage}_{targets_path.stem}"
    out_dir.mkdir(parents=True, exist_ok=True)

    done = load_done_sites(out_dir, args.redo_failures)
    todo = [r for r in targets if r["domain"] not in done]
    print(f"targets={len(targets)} done={len(done)} todo={len(todo)} -> {out_dir}",
          flush=True)
    if not todo:
        print("nothing to do", flush=True)
        return

    has_v6 = await detect_vantage_v6()
    print(f"vantage IPv6: {'available' if has_v6 else 'UNAVAILABLE (degraded mode)'}",
          flush=True)
    if args.ipv6_only:
        if args.resolver == "8.8.8.8":
            args.resolver = "2001:4860:4860::8888"
        if not has_v6:
            sys.exit("--ipv6-only: vantage has no IPv6")
        if await detect_vantage_v4():
            sys.exit("--ipv6-only: IPv4 is still reachable from this process — "
                     "run under `sudo -n -g v6only ...` after scripts/setup_ipv6only.sh")
        print("IPv6-only mode: IPv4 blocked (verified), resolver", args.resolver, flush=True)
    prober = Prober(args.resolver, has_v6)

    # meta.json：保留历史 attempts，附 git 版本与出口地址
    meta_path = out_dir / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    meta.setdefault("vantage", {})["name"] = args.vantage
    meta["vantage"]["ipv6"] = has_v6
    meta["vantage"]["public_ips"] = detect_public_ips()
    meta["target_set"] = {"name": targets_path.name, "size": len(targets),
                          "files": [Path(t).name for t in args.targets]}
    meta["tool"] = {"name": "measure.py", "git_commit": git_commit(),
                    "links": args.links, "scheme": args.scheme, "www_fallback": args.www_fallback,
                    "resolver": args.resolver, "ipv6_only": args.ipv6_only,
                    "page_timeout_ms": PAGE_TIMEOUT_MS,
                    "site_hard_timeout_s": SITE_HARD_TIMEOUT}
    attempt = {"date_start_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "argv": sys.argv[1:], "todo": len(todo),
               "concurrency": args.concurrency}
    meta.setdefault("attempts", []).append(attempt)
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False))

    res_new = not (out_dir / "resources.csv").exists()
    fail_new = not (out_dir / "failures.csv").exists()
    res_f = open(out_dir / "resources.csv", "a", newline="", encoding="utf-8")
    fail_f = open(out_dir / "failures.csv", "a", newline="", encoding="utf-8")
    res_w = csv.DictWriter(res_f, fieldnames=RESOURCE_COLUMNS)
    fail_w = csv.DictWriter(fail_f, fieldnames=FAILURE_COLUMNS)
    if res_new:
        res_w.writeheader()
    if fail_new:
        fail_w.writeheader()

    sem = asyncio.Semaphore(args.concurrency)
    n_done = n_fail = 0
    t0 = time.monotonic()

    async def worker(row, browser):
        nonlocal n_done, n_fail
        async with sem:
            try:
                rows_out, failure = await asyncio.wait_for(
                    measure_site(browser, prober, row, args.vantage, args.links, args.scheme,
                                 args.www_fallback),
                    timeout=SITE_HARD_TIMEOUT + 35 * args.links)
            except Exception as exc:  # 兜底：单站异常/超时不拖垮整轮
                reason = ("site_hard_timeout"
                          if isinstance(exc, asyncio.TimeoutError)
                          else "harness_error")
                rows_out, failure = [], {
                    "site": row["domain"], "country": row.get("country", ""),
                    "in_country_pos": row.get("in_country_pos", ""),
                    "vantage": args.vantage,
                    "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "failure_reason": reason,
                    "failure_detail": type(exc).__name__}
            for r in rows_out:
                res_w.writerow(r)
            if failure:
                fail_w.writerow(failure)
                n_fail += 1
            n_done += 1
            if n_done % 20 == 0 or n_done == len(todo):
                rate = n_done / (time.monotonic() - t0)
                eta_h = (len(todo) - n_done) / rate / 3600 if rate else 0
                print(f"  {n_done}/{len(todo)} ({n_fail} failed, {rate:.2f}/s, "
                      f"ETA {eta_h:.1f}h)", flush=True)
                res_f.flush(); fail_f.flush()

    # 驱动级自愈：Playwright driver/Chromium 崩溃 → 重启驱动继续剩余批次。
    # worker 内部已兜底单站异常；这里兜底的是驱动整体死亡（长跑必遇）。
    batches = list(chunks(todo, args.browser_restart))
    bi, driver_crashes = 0, 0
    while bi < len(batches):
        try:
            async with async_playwright() as pw:
                while bi < len(batches):
                    browser = await pw.chromium.launch()
                    try:
                        await asyncio.gather(*(worker(r, browser)
                                               for r in batches[bi]))
                    finally:
                        try:
                            await browser.close()
                        except Exception:
                            pass                 # 驱动已死时 close 必然失败，无害
                    bi += 1
        except Exception as exc:
            driver_crashes += 1
            print(f"!! playwright driver crashed "
                  f"({type(exc).__name__}: {str(exc).splitlines()[0][:120]}), "
                  f"restart #{driver_crashes} at batch {bi}/{len(batches)}",
                  flush=True)
            res_f.flush(); fail_f.flush()
            if driver_crashes > 100:
                raise                            # 反复崩说明环境坏了，别死循环
            await asyncio.sleep(10)

    attempt["date_end_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    attempt["sites_measured"] = n_done
    attempt["sites_failed"] = n_fail
    attempt["prober_cache"] = prober.cache_stats()
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    res_f.close(); fail_f.close()
    print(f"DONE: {n_done} sites, {n_fail} load failures -> {out_dir}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
