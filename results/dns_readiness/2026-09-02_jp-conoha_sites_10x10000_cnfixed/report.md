# DNS 解析链 IPv6 就绪度 — 2026-09-02_jp-conoha_sites_10x10000_cnfixed

链数据：`data/processed/dns_chain_10x10000.csv`（301,079 主机；zone 顶点 = 注册域起向下逐级 NS 探测；zone 就绪 = ≥1 台 NS 有 AAAA；未检查父 zone 的 AAAA glue → 结果为上界）。分母 = 成功站。

## 1. 三层就绪度：Web（首页 AAAA）/ DNS 链（首页主机 IPv6 可解析）/ 邮件（MX 有 AAAA）

| 国家 | 成功站 | 首页 AAAA | 其中 DNS 链不可解析 | apex 不可解析（全体） | full 站 | full 但依赖不可解析 | 有 MX 的站 | MX 有 AAAA |
|---|---|---|---|---|---|---|---|---|
| Japan | 9,930 | 15.0% | 9.2% | 32.0% | 3.4% | 11.0% | 83.2% | 34.5% |
| China | 9,647 | 31.5% | 13.8% | 12.5% | 15.5% | 17.4% | 60.9% | 13.0% |
| Korea | 9,933 | 19.3% | 1.8% | 59.5% | 9.5% | 2.3% | 56.3% | 25.0% |
| USA | 9,986 | 38.2% | 8.0% | 15.1% | 10.5% | 8.5% | 91.4% | 61.7% |
| Germany | 10,004 | 40.2% | 5.0% | 14.2% | 11.3% | 6.6% | 93.5% | 46.2% |
| India | 9,958 | 40.5% | 2.2% | 15.4% | 19.1% | 2.9% | 69.3% | 58.4% |
| France | 10,002 | 38.3% | 4.7% | 15.2% | 11.0% | 7.1% | 91.5% | 51.2% |
| Italy | 10,000 | 33.5% | 5.8% | 25.9% | 9.3% | 3.7% | 93.5% | 41.9% |
| UK | 10,003 | 44.8% | 4.6% | 13.8% | 9.1% | 4.4% | 91.7% | 61.8% |
| Russia | 9,985 | 6.8% | 14.4% | 42.6% | 2.6% | 14.8% | 85.4% | 38.9% |
| ALL | 99,448 | 30.8% | 6.1% | 24.6% | 10.1% | 7.2% | 81.8% | 45.0% |

## 2. 谁的 DNS 没上 IPv6：阻塞 zone（按受影响的 首页主机 / 依赖主机 计）

| 阻塞 zone（首页） | 站数 |
|---|---|
| impervadns.net | 241 |
| incapdns.net | 217 |
| dnse0.com | 50 |
| dnse1.com | 48 |
| qaxcloudwaf.com | 44 |
| dnse2.com | 40 |
| gds.alibabadns.com | 29 |
| volcgslb.com | 24 |
| volcgslb-mlt.com | 22 |
| cdn20.com | 20 |
| vedcdnlb.com | 18 |
| lolipop.jp | 14 |
| contensis.com | 14 |
| raccourci.fr | 12 |
| wsglb0.com | 12 |

| 阻塞 zone（依赖，主机×站对） | 对数 |
|---|---|
| ax-msedge.net | 16,802 |
| criteo.com | 14,788 |
| naver.com | 7,566 |
| adnxs.com | 7,154 |
| twitter.com | 7,130 |
| ttdns2.com | 5,106 |
| yahoo.co.jp | 4,884 |
| cafe24.com | 4,167 |
| g03.yahoodns.net | 3,993 |
| demdex.net | 3,832 |
| pstatic.net | 3,722 |
| naver.net | 3,713 |
| yimg.jp | 3,560 |
| microad.jp | 3,130 |
| mts.ru | 3,031 |

NS 提供商（阻塞 zone 里**没有 AAAA 的 NS** 的注册域，按受影响主机计；含第三方依赖主机）：

| NS 提供商（无 AAAA） | 不可解析主机数 |
|---|---|
| cafe24.com | 2,314 |
| nic.ru | 2,141 |
| gabia.co.kr | 1,553 |
| gabia.net | 1,552 |
| cafe24.co.kr | 1,423 |
| anycast.me | 1,248 |
| mts.ru | 1,218 |
| mts-ws.net | 1,212 |
| ns-ncloud.com | 1,038 |
| dns.ne.jp | 947 |
| beget.com | 894 |
| beget.pro | 894 |
| beget.ru | 747 |
| domaincontrol.com | 741 |
| alibabadns.com | 736 |

## 3. 链数据覆盖

主机判定分布：{'yes': 233083, 'no': 66141, 'error': 1855}；本轮依赖主机在链数据中缺失：0 对。

