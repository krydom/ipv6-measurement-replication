#!/usr/bin/env python3
"""失败站死亡判定阶梯：用浏览器之外的轻量探测复核 loading-failure。

对 run 目录里「redo 后仍失败」的站点逐一做：
  1. 权威 DNS 复核：NS/SOA/A/AAAA（NXDOMAIN 与 NoAnswer 区分；resolver 抖动排除）
  2. 裸 TCP:443 连接 + TLS(SNI) 握手
  3. 轻量 HTTP GET（HEAD 后备 GET，10s，不执行 JS）
判定（写入 failure_verdict 列）：
  dead_domain           权威 NXDOMAIN（registry 级不存在）
  no_address            域名存在但无 A/AAAA 记录（apex 未配置——不算死亡）
  server_down           解析正常但 TCP/TLS/HTTP 全部无响应
  browser_only_failure  轻量探测有响应（浏览器测不到 → 反爬/JS 依赖嫌疑）
  dns_flaky             浏览器报 dns_not_found 但本次解析正常（resolver 抖动）
输出：<run>/failure_verdicts.csv。纵向分析中只有 dead_domain 进入「死亡」，
且建议再经 24h 复测 + 第二 vantage（住宅网络）确认。

用法：
  # 模式 1：复核一个 run 目录的纯失败站（需要 failures.csv/resources.csv）
  python code/measurement/verify_failures.py --run-dir data/raw/<run名> [--concurrency 30]
  # 模式 2：第二 vantage 复核——只凭仓库里的 failure_verdicts.csv 即可（合作者用）
  python code/measurement/verify_failures.py \\
      --candidates data/raw/<run名>/failure_verdicts.csv \\
      --filter dead_domain,server_down,dns_error \\
      --label jp-home --out data/raw/<run名>/failure_verdicts_jp-home.csv
"""
import argparse
import asyncio
import csv
import socket
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import dns.asyncresolver
import dns.resolver

TIMEOUT = 10.0


def read_csv(p):
    if not Path(p).exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


async def authoritative_status(resolver, domain):
    """返回 nxdomain / no_address / has_address / dns_error"""
    try:
        for rtype in ("A", "AAAA"):
            try:
                await resolver.resolve(domain, rtype)
                return "has_address"
            except dns.resolver.NoAnswer:
                continue
        return "no_address"
    except dns.resolver.NXDOMAIN:
        return "nxdomain"
    except Exception:
        # 二次确认：SOA 查询区分「整域不存在」与「查询失败」
        try:
            await resolver.resolve(domain, "SOA")
            return "no_address"
        except dns.resolver.NXDOMAIN:
            return "nxdomain"
        except Exception:
            return "dns_error"


def tcp_tls_probe(domain):
    """裸 TCP:443 + TLS 握手（同步，线程池里跑）。返回 tls_ok/tcp_ok/none"""
    try:
        with socket.create_connection((domain, 443), timeout=TIMEOUT) as s:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            try:
                with ctx.wrap_socket(s, server_hostname=domain):
                    return "tls_ok"
            except Exception:
                return "tcp_ok"
    except Exception:
        return "none"


def http_probe(domain):
    """轻量 GET（无 JS）。返回状态码或 ''。"""
    for scheme in ("https", "http"):
        try:
            req = urllib.request.Request(
                f"{scheme}://{domain}/", method="GET",
                headers={"User-Agent": "Mozilla/5.0 (research probe)"})
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as r:
                return str(r.status)
        except urllib.error.HTTPError as e:
            return str(e.code)                    # 4xx/5xx 也是「有响应」
        except Exception:
            continue
    return ""


async def verify_one(resolver, loop, row):
    domain, reason = row["site"], row.get("failure_reason", "")
    dns_status = await authoritative_status(resolver, domain)
    if dns_status == "nxdomain":
        verdict = "dead_domain"
        tcp = http = ""
    elif dns_status in ("no_address", "dns_error"):
        verdict = "no_address" if dns_status == "no_address" else "dns_error"
        tcp = http = ""
    else:
        tcp = await loop.run_in_executor(None, tcp_tls_probe, domain)
        http = await loop.run_in_executor(None, http_probe, domain)
        if tcp == "none" and not http:
            verdict = "server_down"
        else:
            verdict = "browser_only_failure"
        if "dns" in reason and dns_status == "has_address":
            verdict = "dns_flaky"
    return {"site": domain, "browser_failure_reason": reason,
            "dns_status": dns_status, "tcp_tls": tcp, "http_status": http,
            "failure_verdict": verdict,
            "verified_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default="", help="模式 1：run 目录")
    ap.add_argument("--candidates", default="",
                    help="模式 2：含 site 列的 CSV（如 failure_verdicts.csv）")
    ap.add_argument("--filter", default="",
                    help="模式 2：只复核 failure_verdict 属于这些值的行（逗号分隔）")
    ap.add_argument("--label", default="", help="第二 vantage 标识（如 jp-home）")
    ap.add_argument("--out", default="", help="输出路径（默认 <run>/failure_verdicts.csv）")
    ap.add_argument("--concurrency", type=int, default=30)
    ap.add_argument("--resolver", default="8.8.8.8")
    args = ap.parse_args()

    if args.candidates:                              # 模式 2：第二 vantage 复核
        rows = read_csv(Path(args.candidates))
        keep = set(args.filter.split(",")) if args.filter else None
        fails, seen = [], set()
        for r in rows:
            if keep and r.get("failure_verdict", "") not in keep:
                continue
            if r["site"] not in seen:
                seen.add(r["site"])
                fails.append({"site": r["site"],
                              "failure_reason": r.get("browser_failure_reason", "")})
        out_path = Path(args.out or Path(args.candidates).parent
                        / f"failure_verdicts_{args.label or 'v2'}.csv")
    elif args.run_dir:                               # 模式 1：run 目录纯失败站
        run_dir = Path(args.run_dir)
        measured = {r["site"] for r in read_csv(run_dir / "resources.csv")}
        fails, seen = [], set()
        for r in read_csv(run_dir / "failures.csv"): # 最新一轮失败（redo 后）
            if r["site"] not in measured and r["site"] not in seen:
                seen.add(r["site"])
                fails.append(r)
        out_path = Path(args.out or run_dir / "failure_verdicts.csv")
    else:
        raise SystemExit("需要 --run-dir 或 --candidates 之一")
    print(f"sites to verify: {len(fails)}", flush=True)

    resolver = dns.asyncresolver.Resolver(configure=False)
    resolver.nameservers = [args.resolver]
    resolver.lifetime = TIMEOUT
    loop = asyncio.get_running_loop()
    from concurrent.futures import ThreadPoolExecutor
    loop.set_default_executor(ThreadPoolExecutor(max_workers=args.concurrency))
    sem = asyncio.Semaphore(args.concurrency)
    out, done = [], 0

    async def worker(row):
        nonlocal done
        async with sem:
            try:
                out.append(await verify_one(resolver, loop, row))
            except Exception as exc:
                out.append({"site": row["site"],
                            "browser_failure_reason": row.get("failure_reason", ""),
                            "dns_status": "", "tcp_tls": "", "http_status": "",
                            "failure_verdict": "verify_error:" + type(exc).__name__,
                            "verified_at": ""})
            done += 1
            if done % 500 == 0:
                print(f"  {done}/{len(fails)}", flush=True)

    await asyncio.gather(*(worker(r) for r in fails))

    if args.label:
        for r in out:
            r["vantage"] = args.label
    cols = ["site", "browser_failure_reason", "dns_status", "tcp_tls",
            "http_status", "failure_verdict", "verified_at"] \
        + (["vantage"] if args.label else [])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print("verdicts:", dict(Counter(r["failure_verdict"] for r in out)))
    print(f"-> {out_path}")


if __name__ == "__main__":
    asyncio.run(main())
