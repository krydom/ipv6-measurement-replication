# Collecting web measurements

The historical runs recorded page requests in Chromium, the DNS records for resource hosts, and IPv6 connection outcomes from Japan. Use the archived pilot to repeat the analysis of those observations. A fresh browser run records the current state of the sites. [Historical replay](../../README.md#replay-the-classifier-on-the-200-site-pilot)

## Run a small collection

Use a dual-stack host with native IPv6 for reachability measurements. From the repository root, in a Python virtual environment, install the browser and resolver dependencies. The last command visits one site from the pilot and writes to a new directory.

```sh
python -m pip install playwright dnspython tldextract
python -m playwright install chromium
python code/measurement/measure.py --targets data/external/ipv6-target-lists-20260827/dataset/sites_pilot_200.csv --vantage local-check --limit 1 --concurrency 1 --out-dir data/raw/local-check
```

On a fresh Linux host, `python -m playwright install --with-deps chromium` also installs system libraries. Keep the research notice and opt-out contact current when operating a measurement host. [Notice template](vantage_notice.html)

`resources.csv` records observed resources and their hosts. `failures.csv` records failed page loads when they occur. `meta.json` records the vantage, settings and collection time. Use the classifier on a completed run.

```sh
python code/analysis/classify.py --run-dir data/raw/local-check --targets data/external/ipv6-target-lists-20260827/dataset/sites_pilot_200.csv
```

## Match the historical protocol

The full runs visited the home page and up to five same-site links. Flags, resolver and timestamps for individual runs are in their `data/raw/<run>/meta.json`. The country study also used repeat visits to failed sites, HTTP or `www` entry checks, and reserve sites. Its Japanese residential follow-up is recorded in the `failure_verdicts_jp-home.csv` tables.

The collector resumes by output directory. When repeating failures for a run that includes reserve sites, supply both the primary and supplement CSVs with separate `--targets` arguments. Keep observations from different vantage points in separate run directories.

| Script | Purpose |
|---|---|
| `measure.py` | Collect browser requests and DNS and connection outcomes. |
| `plan_supplement.py` | Select replacements from the country-specific reserve list. |
| `verify_failures.py` | Distinguish DNS, server and browser failures. |
| `dns_chain.py` | Record DNS delegation and mail-exchanger observations. |
| `make_tranco_targets.py` | Prepare the fixed and newer Tranco cohorts. |
