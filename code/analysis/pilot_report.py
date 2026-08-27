#!/usr/bin/env python3
"""Pilot 门槛判定报告（CLAUDE.md §5.3 预注册规则）。

输入 classify.py 产出的 site_classification.csv，输出 markdown 报告到 results/<run名>/。
门槛：
  1) 整体损耗率，对照原论文 16.8%（Tranco 口径；CrUX 预期更低）
  2) 每国干净成功率 ≥70%（干净 = 首页加载成功）；<70% → 该国降级 case study
  3) 政府站分列（§6.5：中国 70% 判定按非政府站口径解读）
用法：
  python code/analysis/pilot_report.py --run-dir data/raw/<run名>
"""
import argparse
import csv
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BASELINE_LOSS = 0.168
CLEAN_THRESHOLD = 0.70


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run_name = Path(args.run_dir).name

    cls_path = REPO_ROOT / "data/processed" / run_name / "site_classification.csv"
    with open(cls_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    countries = list(dict.fromkeys(r["country"] for r in rows))
    lines = [f"# Pilot 门槛判定 — {run_name}", ""]

    n = len(rows)
    lf = sum(1 for r in rows if r["class_dns"] == "loading_failure")
    lines += [f"## 门槛 1：整体损耗率",
              f"- 损耗 {lf}/{n} = **{lf/n:.1%}**（原论文基线 {BASELINE_LOSS:.1%}）",
              f"- 判定：{'✅ 不高于基线' if lf/n <= BASELINE_LOSS else '⚠️ 高于基线，检查失败原因分布'}",
              ""]

    lines += ["## 门槛 2/3：每国干净成功率（≥70%）", "",
              "| 国家 | 全部 | 非政府站 | 政府站 | 判定 |",
              "|---|---|---|---|---|"]
    verdicts = {}
    for c in countries:
        sub = [r for r in rows if r["country"] == c]
        gov = [r for r in sub if "government" in r["flags"]]
        civ = [r for r in sub if "government" not in r["flags"]]

        def rate(xs):
            ok = sum(1 for r in xs if r["class_dns"] != "loading_failure")
            return (ok / len(xs), ok, len(xs)) if xs else (None, 0, 0)

        ra, oa, na = rate(sub)
        rc, oc, nc = rate(civ)
        rg, og, ng = rate(gov)
        # §6.5：判定按非政府站口径（无政府站时即全部）
        basis = rc if nc else ra
        verdict = "✅ 保留" if basis >= CLEAN_THRESHOLD else "🔻 降级 case study"
        verdicts[c] = (basis, verdict)
        fmt = lambda r_, o, n_: f"{r_:.0%} ({o}/{n_})" if n_ else "—"
        lines.append(f"| {c} | {fmt(ra,oa,na)} | {fmt(rc,oc,nc)} | "
                     f"{fmt(rg,og,ng)} | {verdict} |")

    lines += ["", "## 失败原因分布", ""]
    reasons = {}
    for r in rows:
        if r["failure_reason"]:
            key = (r["country"], r["failure_reason"])
            reasons[key] = reasons.get(key, 0) + 1
    lines += ["| 国家 | 原因 | 数量 |", "|---|---|---|"]
    for (c, reason), cnt in sorted(reasons.items(), key=lambda kv: -kv[1]):
        lines.append(f"| {c} | {reason} | {cnt} |")

    lines += ["", "## AAAA-but-unreachable（新维度）", ""]
    abu = [r for r in rows if r["aaaa_but_unreachable"] == "yes"]
    lines.append(f"- 站点级：{len(abu)} 个"
                 + ("：" + ", ".join(r["site"] for r in abu[:20]) if abu else ""))

    out = REPO_ROOT / "results" / run_name / "pilot_report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
