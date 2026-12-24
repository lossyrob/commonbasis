"""Cove quick navigation. Called with pack.load() by the builder."""


def build(rows):
    names_by_code = {}
    original_names = {}
    selections = {}
    for row in rows:
        build_alias = row["build"]
        code = (row["key"], row["version"])
        name = row["name"]
        names_by_code.setdefault(code, set()).add(name)
        selections[(build_alias, *code)] = name
        if build_alias == "W":
            # The storage agreement preserves bookmarks from the original W archive.
            original_names[code] = name

    labels = {}
    references = {}
    for code, names in sorted(names_by_code.items()):
        key, version = code
        short = f"{key}.{version}"
        ordered = sorted(names, key=lambda name: (name != original_names.get(code), name))
        for position, name in enumerate(ordered, start=1):
            ref = short if position == 1 else f"{short}.{position}"
            references[(code, name)] = ref
            labels[ref] = name

    routes = {}
    for (build_alias, key, version), name in sorted(selections.items()):
        routes[f"{build_alias}/{key}/{version}"] = references[((key, version), name)]
    return {"routes": routes, "labels": labels}
