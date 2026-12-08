import json
import sqlite3


class HistoryRepository:
    def __init__(self, db_path: str = "optpricer.db") -> None:
        self.conn = sqlite3.connect(db_path)
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS calculations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                request_json TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        self.conn.commit()

    def save(self, kind: str, request: dict, result: dict) -> None:
        self.conn.execute(
            "INSERT INTO calculations (kind, request_json, result_json) VALUES (?, ?, ?)",
            (
                kind,
                json.dumps(request, ensure_ascii=False),
                json.dumps(result, ensure_ascii=False),
            ),
        )
        self.conn.commit()

    def recent(self, limit: int = 10) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT kind, request_json, result_json, created_at
            FROM calculations
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [
            {
                "kind": row[0],
                "request": json.loads(row[1]),
                "result": json.loads(row[2]),
                "created_at": row[3],
            }
            for row in rows
        ]
