# Country-list snapshot, August 27, 2026

The primary sample contains 10,000 sites in each of ten countries. Its sources are the July 2026 CrUX country lists and the Chinaz rankings collected on August 27, 2026. Use these dates when citing the inputs. [Dataset construction and schema](../../../docs/dataset/ipv6_dataset_report_en.md) · [Source record](SOURCE.md)

| File or directory | Contents |
|---|---|
| `dataset/sites_10x10000_cnfixed.csv` | Main 100,000-site list with the combined China sample. |
| `dataset/sites_backup_10000_cnfixed.csv` | Reserve list of 1,000 sites per country. |
| `dataset/sites_pilot_200.csv` | Pilot sample of 20 sites per country. |
| `dataset/sites_1000.csv`, `dataset/sites_backup.csv` | Smaller study list and its reserve pool. |
| `sources/` | Chinaz source rows and the consolidated ranking. |
| `intermediate/` | Primary and reserve lists before the China merge. |

Run `python code/common/dataset_rules.py` from the repository root to check the primary sample. Use `list_source` to distinguish the two sources for China and the validated domestic CrUX buckets for rank-stratified analysis. [Construction scripts](../../../code/dataset/README.md)
