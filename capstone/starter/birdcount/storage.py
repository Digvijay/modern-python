"""SQLite storage for bird count reports."""

import sqlite3


class BirdDatabase:
    """Stores reports and calculates totals."""

    def __init__(self, path):
        self.conn = sqlite3.connect(path)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id TEXT NOT NULL,
                volunteer TEXT,
                site TEXT,
                species TEXT NOT NULL,
                count INTEGER,
                seen_at TEXT
            )
        """)

    def add(self, row):
        """Add a single report."""
        self.conn.execute(
            "INSERT INTO reports (report_id, volunteer, site, species, count, seen_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                row["report_id"],
                row["volunteer"],
                row["site"],
                row["species"],
                row["count"],
                row["seen_at"].isoformat(),
            ),
        )

    def totals(self, site=None):
        """Return the totals per site and species, sorted."""
        query = "SELECT site, species, SUM(count), MAX(seen_at) FROM reports"
        if site:
            query += f" WHERE site = '{site}'"
        query += " GROUP BY site, species ORDER BY site, species"
        return self.conn.execute(query).fetchall()

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()
