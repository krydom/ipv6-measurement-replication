# Analysis outputs

A run name links a result to the corresponding records in `data/raw/` and `data/processed/`. Start with the [pilot and cohort checks](../README.md) for complete commands and expected counts.

| Result directory | Generator under `code/analysis/` | Inputs for regeneration |
|---|---|---|
| Dated run directories | `classify.py`, `pilot_report.py`, `country_report.py` | Request and failure CSVs for classification. The pilot report uses site classifications. The country report also uses failure verdicts and request rows for entry-host counts. |
| [cohort_compare](cohort_compare/) | `cohort_compare.py` | Fixed and newer Tranco site classifications. |
| [supply_demand](supply_demand/) | `supply_demand.py` | Country summary and the APNIC, Google and Cloudflare Radar snapshots. |
| [original_paper_validation](original_paper_validation/), [longitudinal](longitudinal/) | `validate_original.py`, `longitudinal.py` | Three USC/ISI rounds. The longitudinal comparison also uses the fixed Tranco run. |
| [asn](asn/) | `asn_report.py` | Request-level IP addresses, site classifications and the RouteViews origin-AS mapping. |
| [dependencies](dependencies/), [structure](structure/) | `dependency_report.py`, `structure_report.py` | Request-level resources, site classifications and the dependency-category lookup. |
| [dns_readiness](dns_readiness/) | `dns_readiness_report.py` | Saved DNS-chain and mail-exchanger observations. |
| [ipv6only](ipv6only/) | `ipv6only_report.py` | Paired dual-stack and IPv6-only browser observations. |
| [insights](insights/) | `insights_report.py` | Site classifications, ASN, structure, longitudinal and supply/demand tables. Request-level rows supply the apex and HTTP-success-only counterfactual checks. |

The `--skip-raw` option on `insights_report.py` regenerates the sections supported by the included tables. It writes a shorter `report.md` in the run's insights directory. Many generated reports have Chinese headings. Their companion CSVs retain the field names used by the scripts.
