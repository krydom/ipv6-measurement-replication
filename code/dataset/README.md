# Constructing the country lists

The July 2026 Chrome User Experience Report (CrUX) lists supply country-level ranks. The China list combines 3,000 CrUX sites with sites from the August 27 Chinaz snapshot to reach 10,000. The released CSVs are ready to use. [Dataset and column definitions](../../docs/dataset/ipv6_dataset_report_en.md) · [Snapshot files](../../data/external/ipv6-target-lists-20260827/README.md)

- `build_dataset.py 10000 1000` reads the country and global CrUX files, assigns sites to countries, and selects 10,000 primary sites and 1,000 reserves per country. For a rebuild, install `tldextract` and set `CC_DIR`, `GLOBAL_FILE` and the output paths to match local copies of the July 2026 inputs. The archived script uses absolute paths from the original build machine.
- `merge_cn.py 3000` builds the combined China sample. Run it in a working directory containing `sites_10x10000.csv` from `intermediate/` and `chinaz_top.csv` from `sources/`. It writes `sites_10x10000_cnfixed.csv` there.
- `fetch_chinaz_top.py` is the collector used for the Chinaz rankings. The original ranking and the dated source rows are included in the snapshot.
