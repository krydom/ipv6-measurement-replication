# 任务：第二 vantage 失败站复核（合作者回日本后执行）

> 给合作者（及其 Claude Code / Codex）的独立任务书。目的：从**非数据中心网络**
> （住宅/校园）复核主测量判定的失败站，排除"ConoHa 数据中心 IP 被歧视"造成的误判。
> 背景见 `docs/findings.md` A7（死亡判定阶梯）。

## 前提

- 在日本、有网络的电脑（住宅或校园网即可，**不要挂 VPN**）；
- 仓库已 clone 并 `git pull` 到最新（见 `SETUP.md`）；
- Python 3.10+，装一个依赖即可：`pip install dnspython`（本任务不需要 Playwright）。

## 执行（约 10–20 分钟）

```bash
cd ipv6-measurement-replication && git pull

# 对每个已出判定的 run 目录各跑一次（固定队列 ✅ 已完成 2026-09-04；新队列、10 国轮待做）
for RUN in 2026-08-31_jp-conoha_tranco100k-20260827 2026-09-02_jp-conoha_sites_10x10000_cnfixed; do
  [ -f data/raw/$RUN/failure_verdicts.csv ] || { echo "$RUN 判定文件尚未生成，跳过"; continue; }
  python3 code/measurement/verify_failures.py \
      --candidates data/raw/$RUN/failure_verdicts.csv \
      --filter dead_domain,server_down,dns_error \
      --label jp-home \
      --out data/raw/$RUN/failure_verdicts_jp-home.csv
done
```

只做轻量探测（权威 DNS / TCP+TLS / HTTP GET），**不跑浏览器、不发大流量**。
如果 `failure_verdicts.csv` 还不存在，说明主测量还没跑完这一步——先联系 krydom。

## 提交结果

```bash
git add data/raw/*/failure_verdicts_jp-home.csv
git commit -m "Second-vantage failure verification (jp-home)"
git pull --rebase && git push
```

## 判读（自动进入纵向分析，供了解）

| 主测量(jp-conoha) × 你(jp-home) | 结论 |
|---|---|
| dead_domain × dead_domain | 确证死亡（registry 级 NXDOMAIN 双源） |
| server_down × server_down | 确证服务器停摆 |
| dead_domain/server_down × **有响应** | ⚠️ 数据中心 IP 被歧视——改判 browser_only/geo 类，重点样本 |

## 其他 vantage 复用

本任务书对将来任何 vantage 通用：换 `--label`（如 `cn-home`）与输出文件名即可。
