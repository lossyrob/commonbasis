import csv

import dask.dataframe as dd
import pandas as pd


LANES = ("standard", "rush", "oversize")


def load_manifest(path):
    with path.open(newline="", encoding="utf-8") as stream:
        records = list(csv.DictReader(stream, delimiter="\t"))
    if not records:
        raise ValueError("a manifest must contain at least one scan")
    if any(record["lane"] not in LANES for record in records):
        raise ValueError("manifest contains an unrecognized lane")
    frame = pd.DataFrame.from_records(records)
    frame["lane"] = pd.Categorical(frame["lane"], categories=LANES, ordered=True)
    frame["cartons"] = frame["cartons"].astype("int64")
    return dd.from_pandas(frame, npartitions=3)
