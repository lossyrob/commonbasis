import csv

from .manifest import LANES


def render_wall(path):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if tuple(row["lane"] for row in rows) != LANES:
        raise ValueError("incoming snapshot does not match the terminal layout")
    return [f"{row['lane']}: {int(row['cartons'])} cartons" for row in rows]
