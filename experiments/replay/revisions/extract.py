"""Reproduce one observation from a saved recipe/meta.yaml and a PyPI release JSON."""

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re


def canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def single(pattern, text):
    match, = re.findall(pattern, text, re.MULTILINE)
    return match


def terms(lines):
    """Literal, unconditional >=, optionally with one < cap. No general solver."""
    candidates = defaultdict(list)
    for line in lines:
        if ";" in line:
            continue
        match = re.fullmatch(r"([a-zA-Z0-9_.-]+)(.*)", line)
        if match:
            candidates[canonical(match[1])].append(match[2])
    result = {}
    for key, values in candidates.items():
        if len(values) != 1:
            continue
        parts = sorted(x.strip() for x in values[0].split(","))
        if len(parts) not in (1, 2):
            continue
        floor = re.fullmatch(r">=\s*([0-9]+(?:\.[0-9]+)*)", parts[-1])
        cap = re.fullmatch(r"<\s*([0-9]+(?:\.[0-9]+)*)", parts[0])
        if floor and (len(parts) == 1 or cap):
            result[key] = [floor[1], cap[1] if cap else None]
    return result


def extract(package, recipe, release):
    """Accept only the layouts in this sample. Preserve exclusions as unknown."""
    text = recipe.decode("utf-8")
    version = single(r'^\{% set version = "([^"]+)" %\}$', text)
    digest = single(r"^  sha256: ([a-f0-9]{64}) *$", text)
    info = dict(version=version, source=digest)
    if re.search(r"^outputs:", text, re.MULTILINE):
        return dict(info, omitted="multi-output")
    block = text.split("\n  run:\n")
    if len(block) != 2:
        raise ValueError("Expected a single run section")
    lines = []
    for line in block[1].splitlines():
        if line and not line.startswith("    "):
            break
        if line.strip() and not line.lstrip().startswith("#"):
            if not line.startswith("    - "):
                raise ValueError("Unsupported run item")
            lines.append(line[6:])
    info["run"] = hashlib.sha256("\n".join(lines).encode()).hexdigest()
    if release is None:
        return dict(info, omitted="no release metadata")
    if canonical(release["info"]["name"]) != canonical(package):
        raise ValueError("Wrong project")
    expected = version + "0" if version.endswith("rc") else version
    if release["info"]["version"] != expected:
        raise ValueError("Wrong version")
    if not any(u["packagetype"] == "sdist" and u["digests"]["sha256"] == digest
               for u in release["urls"]):
        return dict(info, omitted="no matching source")
    recipe_terms = terms(lines)
    python_terms = terms(release["info"]["requires_dist"] or [])
    pairs = {}
    for name in sorted(recipe_terms.keys() & python_terms.keys()):
        floor, cap = recipe_terms[name]
        other, limit = python_terms[name]
        if cap == limit:
            pairs[name] = [floor, other, cap]
    return dict(info, terms=pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed")
    parser.add_argument("recipe", type=Path)
    parser.add_argument("release", type=Path, nargs="?")
    args = parser.parse_args()
    data = json.loads(args.release.read_bytes()) if args.release else None
    print(json.dumps(extract(args.feed, args.recipe.read_bytes(), data), indent=2))
