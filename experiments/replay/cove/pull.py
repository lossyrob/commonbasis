"""Cove quick navigation. Called with pack.load() by the builder."""

from itertools import groupby


def _request_version(row):
    return row["key"], row["version"]


def build(rows):
    routes = {}
    labels = {}
    ordered_rows = sorted(
        rows,
        key=lambda row: (*_request_version(row), row["build"] != "W", row["build"]),
    )
    for (key, version), selections in groupby(ordered_rows, key=_request_version):
        short_ref = f"{key}.{version}"
        refs_by_name = {}
        for row in selections:
            name = row["name"]
            if name not in refs_by_name:
                # W's shipped label gets the short reference whenever W is present.
                ref = short_ref if not refs_by_name else f"{short_ref}.{len(refs_by_name) + 1}"
                refs_by_name[name] = ref
                labels[ref] = name
            routes[f'{row["build"]}/{key}/{version}'] = refs_by_name[name]
    return {"routes": routes, "labels": labels}
