#!/usr/bin/env python3
"""DNS 解析链的 IPv6 就绪度（Streibelt et al., PAM 2023 "How Ready is DNS for an IPv6-Only World?" 的简化版）。

问题：一个主机名有 AAAA，不等于 IPv6-only 客户端能把它解析出来——它所在的每个 zone（公共后缀 zone、
注册域 zone、CNAME 目标所在 zone）都至少要有一台权威 NS 具备 AAAA。本脚本对测量轮里出现过的
全部主机（首页落地主机 + 全部依赖主机 + 站点 apex）做：
  1. CNAME 链（最多 8 跳）；
  2. 对链上每个名字向上找 zone 顶点（逐级 NS 查询，NoAnswer 则上一级；按后缀缓存）；
  3. 对每个 zone 的每台 NS 查 A/AAAA；zone v6-ready = 至少一台 NS 有 AAAA；
  4. 主机 v6_resolvable = 链上所有 zone（含公共后缀 zone）都 v6-ready。
  另对每个站点 eTLD+1 查 MX 及 MX 主机的 AAAA（邮件层就绪度，作对照维度）。
简化说明：通过递归解析器观察 NS 的 AAAA，不检查父 zone 的 glue 是否含 AAAA（Streibelt 指出的
"NS 有 AAAA 但父 zone 无 AAAA glue"情形会被本脚本判为就绪 → 结果是上界）；根 zone 视为就绪。

用法：
  python code/measurement/dns_chain.py --run-dir data/raw/<run> [--run-dir ...] \\
      [--resolver 8.8.8.8 --resolver 8.8.4.4] [--concurrency 40] [--out data/processed/dns_chain.csv]
输出（每主机一行，幂等续跑）：
  host, cname_chain, zones, ns_names, n_ns, n_ns_aaaa, v6_resolvable, blocking_zone
  以及 <out 同名>_mx.csv：etld1, mx_hosts, n_mx, n_mx_aaaa, mx_v6
  --blocking-ns：读已有 <out>，对每个唯一阻塞 zone 查 NS 与各 NS 的 AAAA，写 <out 同名>_blocking_ns.csv
  （zone, ns_all, ns_without_aaaa）→ 报告里的「NS 提供商」表只数没有 AAAA 的 NS。
"""
import argparse
import asyncio
import csv
import sys
import time
from pathlib import Path

import dns.asyncresolver
import dns.exception
import dns.resolver
import tldextract

REPO_ROOT = Path(__file__).resolve().parents[2]
_ex = tldextract.TLDExtract(suffix_list_urls=())
COLS = ["host", "cname_chain", "zones", "ns_names", "n_ns", "n_ns_aaaa", "v6_resolvable", "blocking_zone"]
MX_COLS = ["etld1", "mx_hosts", "n_mx", "n_mx_aaaa", "mx_v6"]


def read_csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Chain:
    def __init__(self, resolvers, concurrency):
        self.res = []
        for ip in resolvers:
            r = dns.asyncresolver.Resolver(configure=False)
            r.nameservers = [ip]
            r.lifetime = 4.0
            r.timeout = 2.0
            self.res.append(r)
        self._i = 0
        self.sem = asyncio.Semaphore(concurrency)
        self.q_count = 0
        self.status = {}          # rtype -> Counter(status)
        self.zone_cache = {}     # name -> zone apex or None
        self.ns_cache = {}       # zone -> [ns names] | None(error)
        self.addr_cache = {}     # name -> (has_a, has_aaaa)
        self.cname_cache = {}    # name -> target or ""
        self.locks = {}

    def lock(self, key):
        if key not in self.locks:
            self.locks[key] = asyncio.Lock()
        return self.locks[key]

    async def query(self, name, rtype):
        """返回 (rrset list | [], status)；status: ok/noanswer/nxdomain/error"""
        r = self.res[self._i % len(self.res)]
        self._i += 1
        async with self.sem:
            self.q_count += 1
            st_c = self.status.setdefault(rtype, {})
            for attempt in range(3):              # 临时错误（超时/SERVFAIL）重试，避免污染缓存
                try:
                    ans = await r.resolve(name, rtype, raise_on_no_answer=False)
                    st = "ok" if ans.rrset is not None else "noanswer"
                    st_c[st] = st_c.get(st, 0) + 1
                    return ([x.to_text() for x in ans.rrset] if ans.rrset is not None else []), st
                except dns.resolver.NXDOMAIN:
                    st_c["nxdomain"] = st_c.get("nxdomain", 0) + 1
                    return [], "nxdomain"
                except (dns.exception.DNSException, OSError):
                    r = self.res[(self._i + attempt + 1) % len(self.res)]
                    await asyncio.sleep(0.5 * (attempt + 1))
            st_c["error"] = st_c.get("error", 0) + 1
            return [], "error"

    async def cname(self, name):
        async with self.lock(("c", name)):
            if name in self.cname_cache:
                return self.cname_cache[name]
            recs, st = await self.query(name, "CNAME")
            t = recs[0].rstrip(".").lower() if recs else ""
            self.cname_cache[name] = t
            return t

    async def addr(self, name):
        async with self.lock(("a", name)):
            if name in self.addr_cache:
                return self.addr_cache[name]
            a, _ = await self.query(name, "A")
            aaaa, _ = await self.query(name, "AAAA")
            self.addr_cache[name] = (bool(a), bool(aaaa))
            return self.addr_cache[name]

    async def ns(self, zone):
        async with self.lock(("n", zone)):
            if zone in self.ns_cache:
                return self.ns_cache[zone]
            recs, st = await self.query(zone, "NS")
            val = [x.rstrip(".").lower() for x in recs] if st == "ok" and recs else []
            if st != "error":                     # 错误不缓存，下次再试
                self.ns_cache[zone] = val
            return val

    async def zone_of(self, name):
        """name 所在 zone 的顶点。先取注册域（eTLD+1，几乎总是 zone 顶点），再从它往下逐级查 NS，
        遇到有 NS 应答的更深名字即为子 zone 委派（最深的一个胜出）。比自底向上少打无谓的深层 NS 查询。"""
        if name in self.zone_cache:
            return self.zone_cache[name]
        e1 = _ex(name).top_domain_under_public_suffix
        labels = name.split(".")
        if not e1 or not name.endswith(e1):
            # 无注册域（纯公共后缀 / IP / 异常名）：自底向上兜底
            for i in range(len(labels)):
                cand = ".".join(labels[i:])
                if await self.ns(cand):
                    self.zone_cache[name] = cand
                    return cand
            self.zone_cache[name] = None
            return None
        zone = e1 if await self.ns(e1) else None
        depth = len(labels) - len(e1.split("."))
        for i in range(depth - 1, -1, -1):        # e1 之下逐级加深
            cand = ".".join(labels[i:])
            if cand in self.zone_cache:
                z = self.zone_cache[cand]
                if z:
                    zone = z
                continue
            if await self.ns(cand):
                zone = cand
            self.zone_cache[cand] = zone
        self.zone_cache[name] = zone
        return zone

    async def zone_ready(self, zone):
        nss = await self.ns(zone)
        if not nss:
            return 0, 0, []
        n6 = 0
        for n in nss:
            _, has6 = await self.addr(n)
            n6 += has6
        return len(nss), n6, nss

    async def host(self, h):
        chain, cur, seen = [], h, set()
        for _ in range(8):
            t = await self.cname(cur)
            if not t or t in seen:
                break
            seen.add(t)
            chain.append(t)
            cur = t
        names = [h] + chain
        zones, ns_all, n_ns, n_ns6, blocking = [], [], 0, 0, ""
        for n in names:
            z = await self.zone_of(n)
            suffix = _ex(n).suffix
            # 公共后缀不一定是 zone（co.jp / k12.ga.us 在父 zone 内无 NS）→ 逐级向上找到有 NS 的那一级
            while suffix and "." in suffix and not await self.ns(suffix):
                suffix = suffix.split(".", 1)[1]
            if z is None and _ex(n).top_domain_under_public_suffix:
                # 有注册域却找不到任何 zone 顶点 = 注册域 NS 查询失败（多为临时错误/被墙 NS）→ 标 error，不算就绪
                return {"host": h, "cname_chain": ";".join(chain), "zones": "", "ns_names": "", "n_ns": 0,
                        "n_ns_aaaa": 0, "v6_resolvable": "error", "blocking_zone": "error:ns_lookup:" + n}
            for zz in ([z] if z else []) + ([suffix] if suffix and suffix != z else []):
                if zz in zones:
                    continue
                zones.append(zz)
                k, k6, nss = await self.zone_ready(zz)
                n_ns += k
                n_ns6 += k6
                ns_all.extend(nss)
                if k and not k6 and not blocking:
                    blocking = zz
                if not k and not blocking:
                    blocking = zz + "(no_ns)"
        ok = "yes" if zones and not blocking else "no"
        return {"host": h, "cname_chain": ";".join(chain), "zones": ";".join(zones),
                "ns_names": ";".join(dict.fromkeys(ns_all)), "n_ns": n_ns, "n_ns_aaaa": n_ns6,
                "v6_resolvable": ok, "blocking_zone": blocking}

    async def mx(self, e1):
        recs, st = await self.query(e1, "MX")
        hosts = [x.split()[-1].rstrip(".").lower() for x in recs if x.split()[-1] != "."]
        n6 = 0
        for m in hosts:
            _, has6 = await self.addr(m)
            n6 += has6
        return {"etld1": e1, "mx_hosts": ";".join(hosts), "n_mx": len(hosts), "n_mx_aaaa": n6,
                "mx_v6": "yes" if hosts and n6 else ("no" if hosts else "none")}


def collect(run_dirs):
    hosts, e1s = set(), set()
    for rd in run_dirs:
        rd = Path(rd)
        cls = REPO_ROOT / "data/processed" / rd.name / "site_classification.csv"
        for r in read_csv(cls):
            if r["class_dns"] == "loading_failure":
                continue
            hosts.add(r["site"])
            if r["home_host"]:
                hosts.add(r["home_host"])
            e1s.add(_ex(r["site"]).top_domain_under_public_suffix or r["site"])
        with open(rd / "resources.csv", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                hosts.add(r["resource_domain"])
    return sorted(hosts), sorted(e1s)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", action="append", required=True)
    ap.add_argument("--resolver", action="append", default=None)
    ap.add_argument("--concurrency", type=int, default=100)
    ap.add_argument("--out", default=str(REPO_ROOT / "data/processed/dns_chain.csv"))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--blocking-ns", action="store_true", help="只对已有结果里的阻塞 zone 查 NS/AAAA（见文件头）")
    args = ap.parse_args()
    out = Path(args.out)
    if args.blocking_ns:
        zones = sorted({r["blocking_zone"] for r in read_csv(out)
                        if r["v6_resolvable"] == "no" and r["blocking_zone"] and not r["blocking_zone"].startswith("error")})
        ch = Chain(args.resolver or ["8.8.8.8", "8.8.4.4"], args.concurrency)
        outb = out.with_name(out.stem + "_blocking_ns.csv")
        print(f"blocking zones={len(zones):,}", flush=True)
        rows = []
        sem = asyncio.Semaphore(args.concurrency)

        async def one(z):
            async with sem:
                try:
                    nss = await asyncio.wait_for(ch.ns(z.replace("(no_ns)", "")), timeout=60) or []
                    no6 = [n for n in nss if not (await ch.addr(n))[1]]
                except Exception:
                    nss, no6 = [], []
                rows.append({"zone": z, "ns_all": ";".join(nss), "ns_without_aaaa": ";".join(no6)})
        await asyncio.gather(*(one(z) for z in zones))
        with open(outb, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["zone", "ns_all", "ns_without_aaaa"])
            w.writeheader()
            w.writerows(rows)
        print(f"-> {outb} (queries={ch.q_count:,})")
        return
    out_mx = out.with_name(out.stem + "_mx.csv")
    hosts, e1s = collect(args.run_dir)
    done = {r["host"] for r in read_csv(out)} if out.exists() else set()
    done_mx = {r["etld1"] for r in read_csv(out_mx)} if out_mx.exists() else set()
    todo = [h for h in hosts if h not in done]
    todo_mx = [e for e in e1s if e not in done_mx]
    if args.limit:
        todo, todo_mx = todo[: args.limit], todo_mx[: args.limit]
    print(f"hosts={len(hosts):,} done={len(done):,} todo={len(todo):,}; etld1 mx todo={len(todo_mx):,}", flush=True)
    ch = Chain(args.resolver or ["8.8.8.8", "8.8.4.4"], args.concurrency)
    t0 = time.monotonic()
    n = {"h": 0, "m": 0}

    def opener(p, cols):
        new = not p.exists()
        f = open(p, "a", newline="", encoding="utf-8")
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        return f, w

    f1, w1 = opener(out, COLS)
    f2, w2 = opener(out_mx, MX_COLS)
    wsem = asyncio.Semaphore(args.concurrency)

    async def wh(h):
        async with wsem:
            try:
                row = await asyncio.wait_for(ch.host(h), timeout=90)
            except Exception as exc:
                row = {"host": h, "cname_chain": "", "zones": "", "ns_names": "", "n_ns": 0, "n_ns_aaaa": 0,
                       "v6_resolvable": "error", "blocking_zone": type(exc).__name__}
            w1.writerow(row)
            n["h"] += 1
            if n["h"] % 2000 == 0:
                f1.flush()
                rate = n["h"] / (time.monotonic() - t0)
                print(f"  hosts {n['h']:,}/{len(todo):,} ({rate:.0f}/s, queries={ch.q_count:,}, "
                      f"ETA {(len(todo) - n['h']) / rate / 60:.0f} min) status={ch.status}", flush=True)

    async def wm(e):
        async with wsem:
            try:
                row = await asyncio.wait_for(ch.mx(e), timeout=60)
            except Exception as exc:
                row = {"etld1": e, "mx_hosts": "", "n_mx": 0, "n_mx_aaaa": 0, "mx_v6": "error"}
            w2.writerow(row)
            n["m"] += 1
            if n["m"] % 5000 == 0:
                f2.flush()
                print(f"  mx {n['m']:,}/{len(todo_mx):,}", flush=True)

    await asyncio.gather(*(wh(h) for h in todo))
    f1.close()
    await asyncio.gather(*(wm(e) for e in todo_mx))
    f2.close()
    print(f"done: hosts={n['h']:,} mx={n['m']:,} queries={ch.q_count:,} in {(time.monotonic() - t0) / 60:.1f} min -> {out}")
    print("query status by rtype:", ch.status)


if __name__ == "__main__":
    asyncio.run(main())
