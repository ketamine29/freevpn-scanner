import json
import os
from pathlib import Path

from scanner.collector import GitHubCollector
from scanner.exporter import export_nodes
from scanner.parser import extract_uris, parse_uri
from scanner.store import Store


def main():
    config = json.loads(Path("config.json").read_text(encoding="utf-8"))
    store = Store(config["scanner"]["database"])
    collector = GitHubCollector(config["github"], token=os.getenv("GITHUB_TOKEN"))

    accepted = 0
    for source, content in collector.collect():
        for uri in extract_uris(content):
            try:
                store.add(parse_uri(uri), source)
                accepted += 1
            except ValueError:
                continue

    nodes = store.all()
    export_nodes(nodes, config["scanner"]["output_dir"])
    print(f"Parsed {accepted} links; database contains {len(nodes)} unique URIs.")


if __name__ == "__main__":
    main()
