# Collection and archive scripts

Run these Bash scripts from the repository root. The [historical replay](../README.md) uses the recorded data and runs directly in Python.

| Script | Purpose |
|---|---|
| `setup_vantage.sh` | Provision a dedicated Linux collection host, including Chromium, system packages and the public research notice. |
| `setup_ipv6only.sh` | Configure the Linux group and IPv4 firewall rule used for the IPv6-only browser experiment. |
| `backup_run.sh` | Package a project measurement run with a SHA-256 checksum and copy it to the project's configured rclone remote. |
| `vt_daily_loop.sh` | Resume dependency classification using the project's VirusTotal academic API access. |

For inputs and output paths, see the [collection protocol](../code/measurement/README.md) and the [archived-data instructions](../README.md#inputs-for-additional-analyses).
