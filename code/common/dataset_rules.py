"""目标数据集的行级规则（2026-08-27 核对；见 docs/dataset/ipv6_dataset_report_en.md）。

测量端与分析端都从这里取规则，不要各自复制判断逻辑：

- 186 行 `classification_method` 含 ``+not_in_own_list``：其 crux_country_bucket
  借自外国榜单（含 12 个错归 USA 的印/韩 .edu 大学）。不改 CSV、不改判归属；
  排名分层分析中排除，国家间比较做 ±186 敏感性检验。
- 7,000 行 Chinaz 来源无 crux_country_bucket：分层时视为"无档位"，
  中国的排名分层结论只基于 CrUX 头部 3,000。
- 域名保持 punycode（xn--）原样，拼 URL / SNI 时不得做 unicode 归一化。
"""
import csv
from pathlib import Path

DATASET_DIR = (Path(__file__).resolve().parents[2]
               / "data/external/ipv6-target-lists-20260827/dataset")
MAIN_CSV = DATASET_DIR / "sites_10x10000_cnfixed.csv"
BACKUP_CSV = DATASET_DIR / "sites_backup_10000_cnfixed.csv"
PILOT_CSV = DATASET_DIR / "sites_pilot_200.csv"


def load_sites(path=MAIN_CSV):
    """读取站点列表，返回 dict 行的 list。域名保持 punycode 原样。"""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def is_not_in_own_list(row):
    """该行的 crux_country_bucket 借自外国榜单（全集共 186 行）。"""
    return "+not_in_own_list" in row["classification_method"]


def has_domestic_bucket(row):
    """crux_country_bucket 是可信的本国档位 —— 排名分层分析只用这些行。

    排除：Chinaz 行（档位为空）与 not_in_own_list 行（档位借自外国榜单）。
    """
    return bool(row["crux_country_bucket"].strip()) and not is_not_in_own_list(row)


def stratification_rows(rows):
    """排名分层分析用的子集（按 crux_country_bucket 分层前先过这层筛）。"""
    return [r for r in rows if has_domestic_bucket(r)]


def sensitivity_split(rows):
    """国家间比较的敏感性检验：返回 (全量, 排除 not_in_own_list 的子集)。

    两套结果都报告；差异应可忽略（186/100,000 ≈ 0.19%）。
    """
    return rows, [r for r in rows if not is_not_in_own_list(r)]


def entry_url(row):
    """测量入口 URL。punycode 原样，跟随重定向由爬虫负责。"""
    return f"https://{row['domain']}/"


if __name__ == "__main__":
    rows = load_sites()
    nol = [r for r in rows if is_not_in_own_list(r)]
    strat = stratification_rows(rows)
    print(f"total={len(rows)}  not_in_own_list={len(nol)}  "
          f"stratifiable={len(strat)}  excluded={len(rows) - len(strat)}")
