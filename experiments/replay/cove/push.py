"""Cove quick navigation. Called with pack.load() by the builder."""


def build(rows):
    selections = {}
    names_by_position = {}
    shipped_names = {}
    for row in rows:
        build_alias = row["build"]
        key, version = row["key"], row["version"]
        name = row["name"]
        selections[build_alias, key, version] = name
        names_by_position.setdefault((key, version), set()).add(name)
        if build_alias == "W":
            shipped_names[key, version] = name

    labels = {}
    references = {}
    for (key, version), names in sorted(names_by_position.items()):
        short_ref = f"{key}.{version}"
        primary_name = shipped_names.get((key, version), min(names))
        references[key, version, primary_name] = short_ref
        labels[short_ref] = primary_name
        for index, name in enumerate(sorted(names - {primary_name}), start=1):
            ref = f"{short_ref}-{index}"
            references[key, version, name] = ref
            labels[ref] = name

    routes = {
        f"{build_alias}/{key}/{version}": references[key, version, name]
        for (build_alias, key, version), name in sorted(selections.items())
    }
    return {"routes": routes, "labels": labels}
