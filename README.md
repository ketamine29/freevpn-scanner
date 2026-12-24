# freevpn-scanner

A small Python MVP that discovers **publicly accessible** VPN configuration links in GitHub files, parses common URI schemes, stores unique links in SQLite, and exports collected URIs.

> This project is a collector/parser, not a VPN quality or availability checker. Finding a URI or opening its TCP port does not prove that a VPN tunnel works.

## Included

- GitHub code-search collector (uses `GITHUB_TOKEN` when run in GitHub Actions).
- URI extraction for VLESS, VMess, Trojan, Shadowsocks, Hysteria2.
- Basic parsing and SQLite deduplication.
- `all.txt`, `all.b64`, and `stats.json` exports.
- Unit tests and a scheduled/manual GitHub Actions workflow.

## Not included yet

- Real tunnel verification using sing-box.
- Correct, tested generation of sing-box / Clash / V2Ray client profiles.
- Full support for every transport and URI extension.
- Regional latency or UDP/QUIC quality measurements.

These are deliberately separate follow-up milestones. Do not label a node "working" based only on parsing or TCP connectivity.

## Requirements

- Python 3.10+
- GitHub token with permission to search public code (GitHub Actions provides `GITHUB_TOKEN`; code search availability and rate limits may vary).

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
# PowerShell:
$env:GITHUB_TOKEN="YOUR_TOKEN"
python main.py
```

The collector searches GitHub's code-search API. GitHub may require authentication and may return rate-limit or permission errors. Those are reported in the run log; the collector does not bypass access controls.

## Output

Files are written to `output/`:
- `all.txt` — one URI per line
- `all.b64` — Base64-encoded newline-separated URI list
- `stats.json` — counts by scheme

SQLite database defaults to `data/scanner.sqlite3`.

## Configuration

Edit `config.json` to tune queries, request timeout, file-size limit, and output paths. Keep concurrency low and do not remove the download-size limits.

## Safety and privacy

Public VPN endpoints are operated by unknown third parties. Their operators may observe metadata and, depending on configuration and traffic, content. Do not use collected nodes for banking, payments, private accounts, or sensitive data. Never commit private VPN links, tokens, credentials, or personal configuration files.

The collector only fetches public GitHub search results and their raw file URLs. Do not add arbitrary URL fetching, private-network targets, or unrestricted redirects.
