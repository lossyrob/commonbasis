"""Turn ordinary file pointers into a disposable Simplex reading.

Read-only input supplied by the original worker. No file reads outside the
given trees. Invalid or absent citations are evidence gaps in the inventory.
"""
import argparse
import json
from pathlib import Path
import re

import project

TOKEN = re.compile(r"`([A-Za-z0-9._/-]+(?:\{[A-Za-z0-9.,_/-]+\}[A-Za-z0-9._/-]*)?)(?::[0-9-]+)?`")


def references(text):
    for ref in TOKEN.findall(text):
        if "/" not in ref or "." not in ref:
            continue
        if "{" in ref:
            stem, _, suffix = ref.partition("{")
            terms, _, last = suffix.partition("}")
            for part in terms.split(","):
                yield stem + part + last
        else:
            yield ref


def build(base, notes):
    facts = {}
    entries = {}
    unlinked = {}
    missing = {}
    for note in sorted(notes.glob("*.md")):
        key = note.stem
        src = "notes/" + note.name
        facts[key] = dict(source=src, observed="What was recorded in an earlier investigation.",
                          sha256=project.fingerprint(notes, note.name))
        for index, text in enumerate(note.read_text(encoding="utf-8").strip().split("\n\n"), 1):
            if not text or text.startswith("#"):
                continue
            item = f"{key}{index}"
            refs = list(dict.fromkeys(references(text)))
            linked = []
            for ref in refs:
                digest = project.fingerprint(base, ref)
                if not digest:
                    missing.setdefault(item, []).append(ref)
                    continue
                ident = f"f{len(facts)}"
                facts[ident] = dict(source=ref, sha256=digest, observed="File cited at the first cut.")
                linked.append(ident)
            if not linked:
                unlinked[item] = text.splitlines()[0][:80]
            entries[item] = dict(goal=f"Recheck paragraph {index} of {note.name}", intent=key, basis=linked,
                                 assessment=text, reopen="A premise or its interpretation changes.")
    return (dict(record="A", milestone="Revisit the capacity notes", update="Inventory only",
                 commitments=entries, facts=facts), missing, unlinked)


def read_at(tree, notes):
    def read(name):
        folder, relative = (notes, Path(name).name) if name.startswith("notes/") else (tree, name)
        return project.source_text(folder, relative)
    return read


def compare(base, new, notes):
    state, missing, unlinked = build(base, notes)
    facts = project.observations(new, state, read=read_at(new, notes))
    planned = project.derive(state, facts, {}, [])
    entries = []
    for row in planned["rows"]:
        name = row["id"]
        files = [(facts[k]["source"], facts[k]["status"]) for k in state["commitments"][name]["basis"]]
        entries.append(dict(id=name, outcome=row["kind"], files=files))
    return dict(unlinked=unlinked, absent_at_start=missing, entries=entries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "new", "notes"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.base, args.new, args.notes), indent=2, ensure_ascii=False))
