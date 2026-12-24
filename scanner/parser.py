import base64
import json
import re
from urllib.parse import unquote, urlsplit

URI_RE = re.compile(
    r"(?i)(?:vless|vmess|trojan|ss|shadowsocks|hysteria2|hy2)://[^\s\"'<>]+"
)
SUPPORTED = {"vless", "vmess", "trojan", "ss", "shadowsocks", "hysteria2", "hy2"}


def extract_uris(text: str) -> list[str]:
    """Extract and de-duplicate supported URI strings from arbitrary text."""
    found = []
    seen = set()
    for candidate in URI_RE.findall(text or ""):
        candidate = candidate.rstrip("),.;]}\\")
        if candidate and candidate not in seen:
            seen.add(candidate)
            found.append(candidate)
    return found


def _parse_vmess(raw: str) -> dict:
    token = raw[len("vmess://"):].strip()
    try:
        decoded = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4))
        data = json.loads(decoded.decode("utf-8"))
    except Exception as exc:
        raise ValueError("Invalid VMess Base64/JSON payload") from exc

    host = data.get("add") or data.get("address")
    port = data.get("port", "")
    if not host:
        raise ValueError("VMess payload has no server address")
    return {
        "scheme": "vmess",
        "host": str(host),
        "port": str(port),
        "name": str(data.get("ps", "")),
        "raw": raw,
    }


def parse_uri(uri: str) -> dict:
    raw = uri.strip()
    if "://" not in raw:
        raise ValueError("Missing URI scheme")
    scheme = raw.split("://", 1)[0].lower()
    if scheme not in SUPPORTED:
        raise ValueError(f"Unsupported URI scheme: {scheme}")
    if scheme == "vmess":
        return _parse_vmess(raw)

    try:
        parsed = urlsplit(raw)
        host = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Invalid URI authority or port") from exc

    # Some legacy Shadowsocks links encode userinfo as base64 before @.
    if scheme in {"ss", "shadowsocks"} and not host and "@" in raw:
        authority = raw.split("://", 1)[1].split("#", 1)[0]
        authority = authority.split("?", 1)[0]
        if "@" in authority:
            hostpart = authority.rsplit("@", 1)[1]
            try:
                parsed_host = urlsplit("ss://" + hostpart)
                host, port = parsed_host.hostname, parsed_host.port
            except ValueError as exc:
                raise ValueError("Invalid Shadowsocks server address") from exc

    if not host:
        raise ValueError("Missing server host")

    return {
        "scheme": "shadowsocks" if scheme in {"ss", "shadowsocks"} else ("hysteria2" if scheme == "hy2" else scheme),
        "host": host,
        "port": str(port or ""),
        "name": unquote(parsed.fragment or ""),
        "raw": raw,
    }
