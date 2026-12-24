import time

import requests


class GitHubCollector:
    """Fetch bounded-size files returned by GitHub public code search."""

    def __init__(self, config: dict, token: str | None = None):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "User-Agent": "freevpn-scanner/0.2",
        })
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self.timeout = int(config.get("request_timeout_seconds", 20))
        self.retries = int(config.get("rate_limit_retries", 3))

    def _get(self, url: str, *, params: dict | None = None):
        for attempt in range(self.retries + 1):
            response = self.session.get(url, params=params, timeout=self.timeout)
            if response.status_code not in (403, 429):
                return response

            # GitHub may signal primary or secondary rate limits.
            message = response.text.lower()
            limited = response.status_code == 429 or "rate limit" in message or "secondary rate" in message
            if not limited:
                return response
            if attempt >= self.retries:
                raise RuntimeError(
                    "GitHub API rate limit persisted after retries. "
                    "Wait for the limit to reset, then rerun the workflow. "
                    f"Retry-After={response.headers.get('Retry-After', 'not supplied')}; "
                    f"X-RateLimit-Reset={response.headers.get('X-RateLimit-Reset', 'not supplied')}."
                )

            retry_after = response.headers.get("Retry-After")
            reset_at = response.headers.get("X-RateLimit-Reset")
            if retry_after and retry_after.isdigit():
                delay = int(retry_after)
            elif reset_at and reset_at.isdigit():
                delay = max(1, int(reset_at) - int(time.time()) + 2)
            else:
                delay = min(60, 15 * (attempt + 1))
            if delay > 180:
                raise RuntimeError(
                    f"GitHub API rate limit reset is {delay}s away; "
                    "stopping instead of consuming the workflow time limit."
                )
            print(f"GitHub API rate limit; retrying in {delay}s ({attempt + 1}/{self.retries}).")
            time.sleep(delay)
        raise RuntimeError("GitHub API request retry loop ended unexpectedly.")

    def collect(self):
        base = self.config.get("api_base", "https://api.github.com").rstrip("/")
        max_repos = int(self.config.get("max_repositories", 30))
        max_files = int(self.config.get("max_files", 60))
        max_bytes = int(self.config.get("max_file_bytes", 1_048_576))
        processed = set()
        count = 0

        for query in self.config.get("queries", []):
            response = self._get(
                f"{base}/search/code",
                params={"q": f'"{query}" in:file', "per_page": min(max_files, 100)},
            )
            if response.status_code in (401, 403, 422):
                print(f"GitHub search unavailable ({response.status_code}); skipping query {query!r}.")
                continue
            response.raise_for_status()

            for item in response.json().get("items", []):
                repo = item.get("repository", {}).get("full_name", "")
                path = item.get("path", "")
                key = (repo, path)
                if not repo or not path or key in processed:
                    continue
                processed.add(key)
                count += 1
                if count > max_files or len({r for r, _ in processed}) > max_repos:
                    return

                metadata_response = self._get(item["url"])
                if not metadata_response.ok:
                    continue
                metadata = metadata_response.json()
                if int(metadata.get("size", max_bytes + 1)) > max_bytes:
                    continue
                raw_url = metadata.get("download_url")
                if not raw_url:
                    continue

                raw_response = self._get(raw_url)
                if raw_response.ok and len(raw_response.content) <= max_bytes:
                    yield f"{repo}/{path}", raw_response.text
