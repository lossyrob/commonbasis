"""Check a recorded case. A bare Git mirror and Django are independent options."""
import argparse
import ast
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parent


def records():
    rows = json.loads((ROOT / "order.json").read_text(encoding="utf-8"))
    return {row["stage"]: row for row in rows}


def leaves(edges):
    return sorted(set(edges).difference(parent for parents in edges.values() for parent in parents))


def detect(edges):
    # A small projection of the recorded tail. No import of project migrations.
    from django.db.migrations.graph import MigrationGraph
    from django.db.migrations.loader import MigrationLoader
    loader = MigrationLoader(None, load=False)
    loader.graph = MigrationGraph()
    for name in edges:
        loader.graph.add_node(("order", name), None)
    for name, parents in edges.items():
        for parent in parents:
            if parent in edges:
                loader.graph.add_dependency("fixture", ("order", name), ("order", parent))
    loader.graph.ensure_not_cyclic()
    return loader.detect_conflicts()


def oid(value):
    if not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError("Expected an object ID")
    return value


class Mirror:
    def __init__(self, folder):
        self.folder = folder.resolve(strict=True)
        if self.git("rev-parse", "--is-bare-repository") != "true":
            raise ValueError("Provide a disposable bare mirror")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "--git-dir=" + str(self.folder), *args], text=True, timeout=60,
            env={"PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1",
                 "GIT_CONFIG_GLOBAL": os.devnull}).rstrip("\n")

    def merge(self, base, proposal):
        return self.git("merge-tree", "--write-tree", "--no-messages", oid(base), oid(proposal))

    @lru_cache(None)
    def dependencies(self, blob):
        tree = ast.parse(self.git("cat-file", "blob", oid(blob)))
        block, = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Migration"]
        parents = []
        for stmt in block.body:
            if not isinstance(stmt, ast.Assign) or not isinstance(stmt.targets[0], ast.Name):
                continue
            key = stmt.targets[0].id
            if key == "replaces":
                raise ValueError("Replacement migration outside this case")
            if key not in {"dependencies", "run_before"}:
                continue
            for entry in stmt.value.elts:
                if isinstance(entry, ast.Call) and ast.unparse(entry) == (
                        "migrations.swappable_dependency(settings.AUTH_USER_MODEL)"):
                    continue
                label, name = ast.literal_eval(entry)
                if label == "order":
                    if key == "run_before":
                        raise ValueError("Reverse edge outside this case")
                    parents.append(name)
        return parents

    def order(self, tree):
        edges = {}
        for line in self.git("ls-tree", oid(tree), "saleor/order/migrations/").splitlines():
            meta, file = line.split("\t")
            if re.fullmatch(r"saleor/order/migrations/[0-9][^/]+\.py", file):
                edges[Path(file).stem] = self.dependencies(meta.split()[-1])
        if any(x not in edges for row in edges.values() for x in row):
            raise ValueError("Missing same-app dependency")
        return edges


def verify(rows, mirror=None, django=False):
    if mirror:
        head = rows["pending"]["object"]
        for base, stage in [("before", "pending"), ("landing", "projected"),
                            ("refresh", "integrated")]:
            if mirror.merge(rows[base]["object"], head) != rows[stage]["tree"]:
                raise ValueError(stage)
    for stage, row in rows.items():
        edges = row["tail"]
        if mirror:
            tree = mirror.git("rev-parse", oid(row["object"]) + "^{tree}")
            if tree != row["tree"]:
                raise ValueError(stage)
            edges = mirror.order(tree)
            if len(edges) != row["count"] or row["tail"] != {
                    k: v for k, v in edges.items() if k >= "0213"}:
                raise ValueError(stage)
        if leaves(edges) != row["leaves"]:
            raise ValueError(stage)
        if django:
            expected = {"order": row["leaves"]} if len(row["leaves"]) > 1 else {}
            if detect(edges) != expected:
                raise ValueError(stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirror", type=Path)
    parser.add_argument("--django", action="store_true")
    args = parser.parse_args()
    sample = records()
    verify(sample, Mirror(args.mirror) if args.mirror else None, args.django)
    for label, record in sample.items():
        print(label, *record["leaves"])
