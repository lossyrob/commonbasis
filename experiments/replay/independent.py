"""Select IDs from a valid history using an in-memory SQLite database."""
from contextlib import closing
from datetime import datetime
import sqlite3


def _time(value):
    # Raw SQLite comparisons require a single fixed-width UTC representation.
    if not isinstance(value, str) or len(value) != 20:
        raise ValueError("Expected a canonical UTC timestamp")
    if datetime.fromisoformat(value[:-1]).isoformat(timespec="seconds") + "Z" != value:
        raise ValueError("Expected a canonical UTC timestamp")
    return value


def ids(rows, mode, at, omit=(), *, annotations_at=None):
    _time(at)
    if mode not in ("historical", "reconstruct", "annotated"):
        raise ValueError("Unknown replay mode")
    if (mode == "annotated") != (annotations_at is not None):
        raise ValueError("Annotated reads need two cutoffs")
    annotations = _time(annotations_at) if annotations_at is not None else at
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            CREATE TABLE records(id TEXT PRIMARY KEY, kind, ref, available, recorded, gap);
            CREATE TABLE needs(child, parent);
            CREATE TABLE omitted(id TEXT PRIMARY KEY);
        """)
        db.executemany("INSERT INTO records VALUES (?,?,?,?,?,?)", (
            (r["id"], r["kind"], r.get("ref"), _time(r["available_at"]),
             None if r["recorded_at"] is None else _time(r["recorded_at"]),
             "gap" in r) for r in rows))
        db.executemany("INSERT INTO needs VALUES (?,?)", (
            (r["id"], dep) for r in rows for dep in r.get("basis", ())))
        db.executemany("INSERT OR IGNORE INTO omitted VALUES (?)", ((key,) for key in omit))

        # A gap is returned itself, but blocks interpretation just like a lost version.
        return [key for key, in db.execute("""
            WITH RECURSIVE eligible AS (
                SELECT * FROM records
                WHERE (kind = 'source' AND available <= :at
                       AND (:mode != 'historical' OR recorded <= :at))
                   OR (kind = 'assertion' AND :mode != 'reconstruct'
                       AND available <= :annotations AND recorded <= :annotations)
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
        """, {"at": at, "mode": mode, "annotations": annotations})]
