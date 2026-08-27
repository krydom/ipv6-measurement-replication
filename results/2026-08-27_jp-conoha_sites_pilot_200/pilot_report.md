# Pilot 门槛判定 — 2026-08-27_jp-conoha_sites_pilot_200

## 门槛 1：整体损耗率
- 损耗 21/200 = **10.5%**（原论文基线 16.8%）
- 判定：✅ 不高于基线

## 门槛 2/3：每国干净成功率（≥70%）

| 国家 | 全部 | 非政府站 | 政府站 | 判定 |
|---|---|---|---|---|
| Japan | 80% (16/20) | 84% (16/19) | 0% (0/1) | ✅ 保留 |
| China | 90% (18/20) | 90% (18/20) | — | ✅ 保留 |
| Korea | 95% (19/20) | 95% (19/20) | — | ✅ 保留 |
| USA | 100% (20/20) | 100% (17/17) | 100% (3/3) | ✅ 保留 |
| Germany | 100% (20/20) | 100% (20/20) | — | ✅ 保留 |
| India | 60% (12/20) | 100% (2/2) | 56% (10/18) | ✅ 保留 |
| France | 80% (16/20) | 76% (13/17) | 100% (3/3) | ✅ 保留 |
| Italy | 95% (19/20) | 93% (14/15) | 100% (5/5) | ✅ 保留 |
| UK | 100% (20/20) | 100% (16/16) | 100% (4/4) | ✅ 保留 |
| Russia | 95% (19/20) | 95% (18/19) | 100% (1/1) | ✅ 保留 |

## 失败原因分布

| 国家 | 原因 | 数量 |
|---|---|---|
| India | TimeoutError: Page.goto: Timeout 30000ms exceeded. | 8 |
| Russia | TimeoutError: Page.goto: Timeout 30000ms exceeded. | 4 |
| Germany | TimeoutError: Page.goto: Timeout 30000ms exceeded. | 2 |
| Italy | TimeoutError: Page.goto: Timeout 30000ms exceeded. | 2 |
| Japan | TimeoutError: Page.goto: Timeout 30000ms exceeded. | 1 |
| China | TimeoutError: Page.goto: Timeout 30000ms exceeded. | 1 |
| USA | Error: Page.goto: net::ERR_HTTP2_PROTOCOL_ERROR at https://ups.com/ | 1 |
| France | TimeoutError: Page.goto: Timeout 30000ms exceeded. | 1 |
| Japan | Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://japanpost.jp/ | 1 |
| Japan | Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://gree-pf.net/ | 1 |
| Japan | Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://gree-apps.net/ | 1 |
| Japan | Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://kuronekoyamato.co.jp/ | 1 |
| China | Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://mioffice.cn/ | 1 |
| China | Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://shopee.io/ | 1 |
| Korea | TimeoutError: Page.goto: Timeout 30000ms exceeded. | 1 |
| India | Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://bihar.gov.in/ | 1 |
| India | Error: Page.goto: net::ERR_CONNECTION_RESET at https://parivahan.gov.in/ | 1 |
| France | Error: Page.goto: net::ERR_CONNECTION_REFUSED at https://ouest-france.fr/ | 1 |
| France | Error: Page.goto: net::ERR_CONNECTION_REFUSED at https://maxifoot.fr/ | 1 |
| France | Error: Page.goto: net::ERR_CONNECTION_RESET at https://leclercdrive.fr/ | 1 |
| France | Error: Page.goto: net::ERR_CONNECTION_RESET at https://urssaf.fr/ | 1 |

## AAAA-but-unreachable（新维度）

- 站点级：0 个
