# Report figures

Run these commands from the repository root with the [analysis environment](../README.md#set-up-the-analysis-environment) active.

| Output files | Command | Inputs |
|---|---|---|
| `paper_*.pdf` and `paper_*.png` | `python code/analysis/paper_figures.py` | Checked-in tables under `results/`. |
| `supply_demand_<run>.pdf` and `.png` | `python -X utf8 code/analysis/supply_demand.py` | Country summary and the three user-side snapshots. |
| `asn_providers_<run>.pdf` and `.png` | `python -X utf8 code/analysis/asn_report.py --run 2026-09-02_jp-conoha_sites_10x10000_cnfixed` | Full request archive, site classifications, RouteViews data and the `pyasn` package. The resulting figure is included for building the report. |

For a single plot, use its filename stem after `paper_`. For example, `python code/analysis/paper_figures.py --only hosting` regenerates the hosting-network comparison. Other stems include `trajectory`, `country_scopes`, `counterfactual`, `deps_vs_class`, `aaaa_by_class`, `optout`, `ipv6only`, `funnel`, `apex_trap` and `web_vs_mx`.
## Redraw the hosting-provider figure from the saved ASN table

To reproduce the report figure without rerunning address-to-AS lookups, run this Python block from the repository root. The eight input columns are the ones written by `asn_report.py`. Its plotting function also takes an IPv6 flag, which is true for rows with an IPv6 hosting category in `bucket6`.

```python
from pathlib import Path
import sys
import pandas as pd

sys.path.insert(0, "code/analysis")
from asn_report import COUNTRIES, make_figure

run = "2026-09-02_jp-conoha_sites_10x10000_cnfixed"
sites = pd.read_csv(Path("results/asn") / run / "site_asn.csv", dtype=str, keep_default_na=False)
sites["has_ipv6"] = sites["bucket6"] != ""
make_figure(run, COUNTRIES, list(sites.itertuples(index=False, name=None)), Path("figures"))
```
