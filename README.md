# IPv6 by Proxy

Ruiyang Kong and Sihao Liu studied how often a website can load over IPv6, including the hosts that serve its images, scripts and other resources. This repository reproduces the server-side classification of Thottungal Valapu and Heidemann and applies it to two Tranco top-100,000 lists and ten country-specific lists measured from Japan. [Course report (PDF)](docs/paper/imc2026/main.pdf) · [Original IMC 2025 paper](https://doi.org/10.1145/3730567.3764467)

## Set up the analysis environment

Run the commands below from the repository root. The analysis was tested with Python 3.13.11. The pilot and cohort comparison use the Python standard library. The plots also use pandas and Matplotlib.

```sh
git clone https://github.com/krydom/ipv6-measurement-replication.git
cd ipv6-measurement-replication
python -m venv .venv
```

On macOS or Linux, use `python3` to create the environment if needed, then run `source .venv/bin/activate`. In Windows PowerShell, run `.\.venv\Scripts\Activate.ps1`. Install the versions used to check the figures.

```sh
python -m pip install pandas==2.3.3 matplotlib==3.10.7
```

## Replay the classifier on the 200-site pilot

The checkout includes the pilot's recorded browser requests, connection outcomes and page-load failures. Replay them locally. The `_replay` suffix puts the new CSVs alongside the archived results.

```sh
python code/common/dataset_rules.py
python code/analysis/classify.py --run-dir data/raw/2026-08-27_jp-conoha_sites_pilot_200 --targets data/external/ipv6-target-lists-20260827/dataset/sites_pilot_200.csv --suffix _replay
```

The first command checks the ten-country input list and prints `total=100000  not_in_own_list=186  stratifiable=92814  excluded=7186`. The classifier writes one row per site to `data/processed/2026-08-27_jp-conoha_sites_pilot_200/site_classification_replay.csv`. In the `TOTAL` row of `results/2026-08-27_jp-conoha_sites_pilot_200/summary_by_country_replay.csv`, check these values against the [archived summary](results/2026-08-27_jp-conoha_sites_pilot_200/summary_by_country.csv).

| Sites | Failed to load | Measured | DNS full | DNS partial | DNS IPv4-only |
|---:|---:|---:|---:|---:|---:|
| 200 | 21 | 179 | 17 | 19 | 143 |

A site is *full* when its landing host and every resource host have an AAAA record. It is *partial* when the landing host has AAAA but a resource host lacks it. A loaded site whose landing host lacks AAAA is *IPv4-only*. These three shares use the 179 loaded sites as their denominator. The separate `class_reach` column uses observed IPv6 connectivity.

## Reproduce the cohort comparison and report figures

Use the saved classifications to compare the fixed Tranco list (Z3Z3G) with the August 2026 list (W36Q9). Then rebuild the country-level supply and demand table and the figures from the recorded results.

```sh
python -X utf8 code/analysis/cohort_compare.py --fixed data/processed/2026-08-28_jp-conoha_tranco100k-20241016/site_classification.csv --fresh data/processed/2026-08-31_jp-conoha_tranco100k-20260827/site_classification.csv
python -X utf8 code/analysis/supply_demand.py
python code/analysis/paper_figures.py
```

| Output | Check |
|---|---|
| [Cohort comparison](results/cohort_compare/report.md) | 67,709 sites appear on both lists. Their classifications agree for 98.8%. Among loaded sites, 14.6% are full on the fixed list and 15.7% on the newer list. |
| [Supply and demand table](results/supply_demand/2026-09-02_jp-conoha_sites_10x10000_cnfixed/supply_demand.csv) | Ten country rows. The inputs are the saved country summary and snapshots from APNIC, Google and Cloudflare Radar. |
| [Figures](figures/) | The plotting script writes 11 `paper_*` plots in both PDF and PNG. For the ten-country comparison alone, use `--only country_scopes`. |

The report also uses a hosting-provider figure. The [figure index](figures/README.md#redraw-the-hosting-provider-figure-from-the-saved-asn-table) shows how to rebuild it from the included site-to-AS table.

The ten-country summary counts 106,092 site records including replacements. Of the 99,448 that loaded, 10,044 were DNS full, 20,593 partial and 68,811 IPv4-only. These are the counts underlying the country comparison. [Country summary](results/2026-09-02_jp-conoha_sites_10x10000_cnfixed/summary_by_country.csv) · [Report source and build instructions](docs/paper/imc2026/README.md)

## Inputs for additional analyses

- **Full measurement runs.** The site classifications and result tables are included. To reclassify a full run from individual requests, ask a project author for that run's archive and SHA-256 checksum. Verify the archive and extract its run directory under `data/raw/` so that `data/raw/<run>/resources.csv` is present. The content-only classification also needs the matching `dep_categories.csv` supplied to `classify.py --dep-categories`. [Analysis outputs and their inputs](results/README.md)
- **Original paper validation.** Request `USC-LANDER/ipv6-nonbinary-adoption-server-20241016` from USC/ISI. Place the supplied `2024-11-15/`, `2025-04-15/` and `2025-07-23/` directories under `data/external/ipv6-nonbinary-adoption-server-20241016/`, then run `python -X utf8 code/analysis/validate_original.py`. The archived home-page-plus-five-links comparison reports 100% precision and recall against the authors' full-site list in each round. [USC/ISI data request](https://ant.isi.edu/datasets/ipv6/) · [Validation results](results/original_paper_validation/report.md)
- **Fresh observations.** The paper used a dual-stack network in Japan. A new collection samples today's DNS, website content and network paths. The recorded observations above are the inputs for reproducing the historical results. [Collection protocol](code/measurement/README.md) · [Country-list construction](docs/dataset/ipv6_dataset_report_en.md)
