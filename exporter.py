import base64
import json
from pathlib import Path


def export_nodes(nodes: list[dict], output_dir: str) -> None:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    uris = [node["uri"] for node in nodes]
    joined = "\n".join(uris)
    (output / "all.txt").write_text(joined + ("\n" if joined else ""), encoding="utf-8")
    encoded = base64.b64encode(joined.encode("utf-8")).decode("ascii")
    (output / "all.b64").write_text(encoded + "\n", encoding="utf-8")

    counts = {}
    for node in nodes:
        counts[node["scheme"]] = counts.get(node["scheme"], 0) + 1
    (output / "stats.json").write_text(
        json.dumps({"total": len(nodes), "by_scheme": counts}, indent=2),
        encoding="utf-8",
    )
