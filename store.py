import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS nodes (
    id INTEGER PRIMARY KEY,
    uri TEXT NOT NULL UNIQUE,
    scheme TEXT NOT NULL,
    host TEXT,
    port TEXT,
    name TEXT,
    source TEXT,
    first_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_seen TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class Store:
    def __init__(self, path: str):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript(SCHEMA)

    def connect(self):
        return sqlite3.connect(self.path)

    def add(self, parsed: dict, source: str) -> bool:
        with self.connect() as db:
            cursor = db.execute(
                """INSERT INTO nodes(uri, scheme, host, port, name, source)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(uri) DO UPDATE SET last_seen=CURRENT_TIMESTAMP""",
                (
                    parsed["raw"], parsed["scheme"], parsed.get("host"),
                    parsed.get("port"), parsed.get("name"), source
                ),
            )
            return cursor.rowcount > 0

    def all(self) -> list[dict]:
        with self.connect() as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute(
                "SELECT * FROM nodes ORDER BY scheme, host, port"
            )]
