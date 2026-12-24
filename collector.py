import requests


class GitHubCollector:
    """Fetch bounded-size files returned by GitHub public code search."""

    def __init__(self, config: dict, token: str | None = None):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "User-Agent": "freevpn-scanner/0.1",
        })
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self.timeout = int(config.get("request_timeout_seconds", 20))

    def collect(self):
        base = self.config.get("api_base", "https://api.github.com").rstrip("/")
        max_repos = int(self.config.get("max_repositories", 30))
        max_files = int(self.config.get("max_files", 60))
        max_bytes = int(self.config.get("max_file_bytes", 1_048_576))
        processed = set()
        count = 0

        for query in self.config.get("queries", []):
            response = self.session.get(
                f"{base}/search/code",
                params={"q": f'"{query}" in:file', "per_page": min(max_files, 100)},
                timeout=self.timeout,
            )
            if response.status_code in (401, 403, 422):
                print(f"GitHub search unavailable ({response.status_code}); check token, permissions, or rate limit.")
                continue
            response.raise_for_status()

            items = response.json().get("items", [])
            for item in items:
                repo = item.get("repository", {}).get("full_name", "")
                path = item.get("path", "")
                key = (repo, path)
                if not repo or not path or key in processed:
                    continue
                processed.add(key)
                count += 1
                if count > max_files or len({r for r, _ in processed}) > max_repos:
                    return

                metadata_response = self.session.get(item["url"], timeout=self.timeout)
                if not metadata_response.ok:
                    continue
                metadata = metadata_response.json()
                if int(metadata.get("size", max_bytes + 1)) > max_bytes:
                    continue
                raw_url = metadata.get("download_url")
                if not raw_url:
                    continue

                raw_response = self.session.get(raw_url, timeout=self.timeout)
                if raw_response.ok and len(raw_response.content) <= max_bytes:
                    yield f"{repo}/{path}", raw_response.text
