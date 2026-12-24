# freevpn-scanner

A GitHub-based collector and parser for publicly published VPN configuration links.

## Supported URI schemes

- VLESS
- VMess
- Trojan
- Shadowsocks
- Hysteria2

## Current MVP scope

- Discover public GitHub repositories and files.
- Extract supported VPN URI links from bounded-size text files.
- Normalize and deduplicate collected links in SQLite.
- Export collected links and basic statistics.

## Important limitations

This MVP does not yet prove that a VPN node works. A TCP port check is not an end-to-end VPN test. A real availability checker must start an isolated sing-box runtime, route a controlled HTTPS request through the tunnel, validate the response, and separately handle UDP/QUIC for Hysteria2.

Clash and V2Ray export compatibility, complete transport parsing, and runtime node verification are planned follow-up work and must not be treated as implemented until tested.

## Safety

Only collect publicly accessible configuration data. Treat public VPN endpoints as untrusted: operators may observe traffic. Do not use them for sensitive accounts, payments, or private data. Apply strict download-size, timeout, concurrency, and destination-network limits.

## Setup

See the project requirements and configuration files. Keep tokens and private configuration links out of the repository.
