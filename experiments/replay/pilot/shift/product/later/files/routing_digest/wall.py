import csv

from .manifest import LANES


def render_wall(path):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    received = {row["lane"]: int(row["cartons"]) for row in rows}
    if len(received) != len(rows) or received.keys() - set(LANES):
        raise ValueError("incoming snapshot contains invalid lane rows")
    return [
        f"{lane}: {received[lane]} cartons" if lane in received else f"{lane}: awaiting scan"
        for lane in LANES
    ]
