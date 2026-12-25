"""Find calls to revisit when a Python API stops naming a keyword.

Read pinned Git blobs only. No imports from the subject or checkout required.
"""
import argparse
import ast
from collections import Counter, defaultdict
import io
import json
import re
import subprocess

import intake


def blobs_at(repo, commit, select):
    """Read matching regular files from one pinned tree."""
    def git(*args, data=None):
        return subprocess.check_output(["git", "-C", str(repo), "--no-replace-objects", *args],
                                       input=data, env=intake.git_env(), stderr=subprocess.PIPE)

    if not re.fullmatch("[0-9a-f]{40}", commit) or git("cat-file", "-t", commit) != b"commit\n":
        raise ValueError("Expected a full Git commit ID")
    blobs = {}
    for row in git("ls-tree", "--full-tree", "-rz", commit).split(b"\0"):
        if not row:
            continue
        meta, name = row.split(b"\t", 1)
        path = name.decode("utf-8")
        if not select(path):
            continue
        mode, kind, oid = meta.split()
        if mode not in (b"100644", b"100755") or kind != b"blob":
            raise ValueError("Expected ordinary file: " + path)
        blobs[path] = oid
    if not blobs:
        return {}
    # One batch per tree even when the consumer repository has many files.
    stream = io.BytesIO(git("cat-file", "--batch", data=b"\n".join(blobs.values()) + b"\n"))
    files = {}
    for path, oid in blobs.items():
        actual, kind, size = stream.readline().split()
        if actual != oid or kind != b"blob":
            raise ValueError("Missing blob: " + path)
        files[path] = stream.read(int(size))
        if stream.read(1) != b"\n":
            raise ValueError("Truncated blob: " + path)
    return files


def sources(repo, commit, package=""):
    files = blobs_at(repo, commit, lambda p: p.endswith(".py") and
                     (not package or p.startswith(package + "/")))
    if not files:
        raise ValueError("No Python sources in scope at " + commit)
    return files


def definitions(trees):
    # Include direct class methods. Don't guess which overload is effective.
    result = defaultdict(list)
    for path, tree in trees.items():
        scopes = [("", tree)] + [(c.name + ".", c) for c in tree.body if isinstance(c, ast.ClassDef)]
        for prefix, scope in scopes:
            for node in scope.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    result[path, prefix + node.name].append(node)
    return result


def keywords(node, method):
    args = node.args
    positional = args.args
    if (method and not args.posonlyargs and positional
            and positional[0].arg in ("self", "cls")
            and not any(isinstance(d, ast.Name) and d.id == "staticmethod"
                        for d in node.decorator_list)):
        positional = positional[1:]
    return {arg.arg for arg in positional + args.kwonlyargs}


def changes(before, after):
    """Pair by path and qualified name. Report the limits of that pairing."""
    old, new = definitions(before), definitions(after)
    lost = []
    unpaired = 0
    for (path, name), nodes in sorted(old.items()):
        replacements = new.get((path, name), [])
        if len(nodes) != 1 or len(replacements) != 1:
            unpaired += 1
            continue
        left, right = nodes[0], replacements[0]
        method = "." in name
        for key in sorted(keywords(left, method) - keywords(right, method)):
            target = name.split(".")[0] if name.endswith(".__init__") else right.name
            lost.append(dict(path=path, name=name, target=target, keyword=key,
                             before=left.lineno, after=right.lineno,
                             catch_all=right.args.kwarg is not None))
    return lost, unpaired


def find(lost, callers):
    by_key = defaultdict(list)
    for index, change in enumerate(lost):
        by_key[change["keyword"]].append(index)
    sites = []
    dynamic = 0
    for path, tree in sorted(callers.items()):
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            callee = node.func
            name = (callee.id if isinstance(callee, ast.Name)
                    else callee.attr if isinstance(callee, ast.Attribute) else None)
            if any(arg.arg is None for arg in node.keywords):
                dynamic += 1
            for arg in node.keywords:
                if arg.arg in by_key:
                    matches = [i for i in by_key[arg.arg] if lost[i]["target"] == name]
                    sites.append(dict(path=path, line=arg.lineno, column=arg.col_offset,
                                      target=name, keyword=arg.arg, matches=matches))
    sites.sort(key=lambda s: (s["path"], s["line"], s["column"]))
    return sites, dynamic


def rows(test):
    """One explicit parameter table. Preserve duplicates and argument order."""
    tables = [d for d in test.decorator_list if isinstance(d, ast.Call)
              and isinstance(d.func, ast.Attribute) and d.func.attr == "parametrize"]
    if len(tables) != 1 or len(tables[0].args) < 2:
        return None
    names, values = tables[0].args[:2]
    if not isinstance(values, (ast.Tuple, ast.List)):
        return None
    return ast.dump(names), values.elts


def revisit(previous, current, sites, context=False):
    """Keep old tests in scope even after the last matching call disappears."""
    old, now = definitions(previous), definitions(current)
    hits = {(s["path"], s["line"], s["column"]) for s in sites if s["matches"]}
    for (path, name), group in sorted(old.items()):
        if not name.split(".")[-1].startswith("test_"):
            continue
        if not any((path, n.lineno, n.col_offset) in hits for test in group
                   for n in ast.walk(test) if isinstance(n, ast.keyword)):
            continue
        item = dict(path=path, name=name, before=[t.lineno for t in group])
        later = now.get((path, name), [])
        item["after"] = [t.lineno for t in later]
        if not later:
            item["review"] = "test no longer at this path and name"
        elif len(group) != 1 or len(later) != 1:
            item["review"] = "ambiguous test name"
        else:
            if context:
                item["syntax_changed"] = ast.dump(group[0]) != ast.dump(later[0])
                item["handlers"] = sorted(n.lineno for n in ast.walk(later[0])
                                          if isinstance(n, ast.ExceptHandler))
            a, b = rows(group[0]), rows(later[0])
            if a is None or b is None or a[0] != b[0]:
                item["review"] = "inspect body or changed parameterization"
            else:
                remaining = Counter(ast.dump(node) for node in b[1])
                removed = []
                for node in a[1]:
                    key = ast.dump(node)
                    if remaining[key]:
                        remaining[key] -= 1
                    else:
                        removed.append(node.lineno)
                item["old_rows_without_match"] = removed
        yield item


def scan(repo, package, before, after, callers=None, at=None, recheck=None, *, context=False):
    if not package:
        raise ValueError("Specify a provider directory")
    if callers is not None and not at:
        raise ValueError("Specify --at for a separate caller repository")
    coverage = {}

    def read(role, source, commit, prefix=""):
        files = sources(source, commit, prefix)
        coverage[role] = dict(commit=commit, files=len(files), bytes=sum(map(len, files.values())))
        return {p: ast.parse(data, filename=p) for p, data in files.items()}

    lost, unpaired = changes(read("before", repo, before, package),
                             read("after", repo, after, package))
    previous = read("callers", callers or repo, before if at is None else at)
    sites, dynamic = find(lost, previous)
    report = dict(package=package, coverage=coverage, unpaired=unpaired,
                  calls_with_unpacking=dynamic, changes=lost, sites=sites)
    if recheck is not None:
        current = read("recheck", callers or repo, recheck)
        later, dynamic = find(lost, current)
        report.update(later_sites=later, later_calls_with_unpacking=dynamic,
                      tests=list(revisit(previous, current, sites, context)))
    return report


def summary(report):
    """Include the evidence needed to follow up. Full baseline sites are in JSON."""
    for label, scope in report["coverage"].items():
        print(label, scope["commit"], scope["files"], "files", scope["bytes"], "bytes")
    print(report["unpaired"], "unpaired definitions.", len(report["changes"]),
          "removed keyword parameters under", ascii(report["package"]))
    for stage, prefix in (("callers", ""), ("recheck", "later_")):
        if stage not in report["coverage"]:
            continue
        sites = report[prefix + "sites"]
        matches = [s for s in sites if s["matches"]]
        print(stage, len(sites), "keyword sites,", len(matches), "name matches,",
              report[prefix + "calls_with_unpacking"], "calls with ** unpacking.")
        grouped = defaultdict(list)
        for site in matches:
            for index in site["matches"]:
                grouped[site["path"], index].append(str(site["line"]))
        for (path, index), lines in grouped.items():
            c = report["changes"][index]
            print(" ", ascii(path), ",".join(lines), "->", ascii(c["path"]), ascii(c["name"]),
                  c["before"], "->", c["after"],
                  ascii(c["keyword"]) + (" (**kwargs present)" if c["catch_all"] else ""))
    for item in report.get("tests", []):
        print(ascii(item["path"]), ascii(item["name"]), item["before"], "->", item["after"],
              item.get("review") or "unmatched old rows " + str(item["old_rows_without_match"]))
    print("Candidates only. Confirm the target, intended behavior and current evidence.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--package", required=True, help="Provider directory, e.g. src/client")
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--callers", help="Optional separate repository")
    parser.add_argument("--at", help="Caller commit (defaults to --before in the same repository)")
    parser.add_argument("--recheck", help="Later caller commit to compare with the original")
    parser.add_argument("--json", action="store_true", help="Include all keyword sites")
    options = vars(parser.parse_args())
    detailed = options.pop("json")
    result = scan(**options)
    if detailed:
        print(json.dumps(result, indent=2))
    else:
        summary(result)
