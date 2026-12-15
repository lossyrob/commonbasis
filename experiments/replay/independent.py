"""Select IDs from a valid history using an in-memory SQLite database."""
from contextlib import closing
import sqlite3


def ids(rows, mode, at, omit=()):
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            CREATE TABLE records(id TEXT PRIMARY KEY, kind, ref, available, recorded, gap);
            CREATE TABLE needs(child, parent);
            CREATE TABLE omitted(id TEXT PRIMARY KEY);
        """)
        db.executemany("INSERT INTO records VALUES (?,?,?,?,?,?)", (
            (r["id"], r["kind"], r.get("ref"), r["available_at"], r["recorded_at"],
             "gap" in r) for r in rows))
        db.executemany("INSERT INTO needs VALUES (?,?)", (
            (r["id"], dep) for r in rows for dep in r.get("basis", ())))
        db.executemany("INSERT OR IGNORE INTO omitted VALUES (?)", ((key,) for key in omit))

        # A gap is returned itself, but blocks interpretation just like a lost version.
        return [key for key, in db.execute("""
            WITH RECURSIVE eligible AS (
                SELECT * FROM records WHERE available <= :at AND
                    ((:mode = 'historical' AND recorded <= :at)
                     OR (:mode = 'reconstruct' AND kind = 'source'))
            ), chosen AS (
                SELECT id FROM eligible AS e
                WHERE id NOT IN omitted AND NOT EXISTS (
                    SELECT 1 FROM eligible AS newer
                    WHERE newer.ref = e.ref AND newer.available > e.available
                )
            ), blocked(id) AS (
                SELECT id FROM records WHERE gap OR id NOT IN chosen
                UNION
                SELECT child FROM needs JOIN blocked ON parent = blocked.id
            )
            SELECT id FROM chosen
            EXCEPT SELECT child FROM needs JOIN blocked ON parent = blocked.id
            ORDER BY id
        """, {"at": at, "mode": mode})]
