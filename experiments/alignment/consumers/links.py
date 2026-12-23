"""Resolve this tree's simple inline Markdown links. No labels or review key."""
from dataclasses import dataclass
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote, urlsplit


INLINE = re.compile(r'\[[^\]]*\]\(([^\s()]+)\)')
PIN = re.compile(r'/lossyrob/(?:simplex|commonbasis)/blob/([0-9a-f]{40})/(.+)')


@dataclass(frozen=True)
class Use:
    location: str
    revision: str
    fragment: str
    line: str

    def context(self):
        return f"{self.location}:{self.line}\n"


def resolve(page, href):
    url = urlsplit(href)
    path = unquote(url.path)
    if url.scheme or url.netloc:
        match = PIN.fullmatch(path)
        if url.scheme != "https" or url.netloc != "github.com" or not match:
            return None
        revision, path = match.groups()
    elif path and not path.startswith("/"):
        revision = ""
        path = posixpath.normpath(posixpath.join(posixpath.dirname(page), path))
    else:
        return None
    return path, revision, unquote(url.fragment)


def references(root, target):
    for file in sorted(root.rglob("*.md")):
        page = file.relative_to(root).as_posix()
        fenced = False
        for n, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            for href in INLINE.findall(line):
                result = resolve(page, href)
                if result and result[0] == target:
                    yield Use(f"{page}:{n}", result[1], result[2], line)


def resolves(text, fragment):
    """The account uses unique plain headings and one pinned line range."""
    if text is None:
        return False
    if not fragment:
        return True
    lines = text.splitlines()
    span = re.fullmatch(r"L(\d+)(?:-L(\d+))?", fragment)
    if span:
        first, last = span.groups()
        return 1 <= int(first) <= int(last or first) <= len(lines)
    headings = (re.sub(r'[^\w -]', '', h.lower()).replace(" ", "-")
                for h in re.findall(r'^#{1,6} (.+)$', text, re.MULTILINE))
    return fragment in headings


def plan(root: Path, target, pinned, withdrawn=None):
    """Separate one shared repair from the meaning of each use."""
    path = root / target
    texts = {"": path.read_text(encoding="utf-8") if path.is_file() else None}
    uses = list(references(root, target))
    repairs = {}
    for use in uses:
        if use.revision not in texts:
            texts[use.revision] = pinned(use.revision, target)
        text = texts[use.revision]
        if not resolves(text, use.fragment):
            # Restore a missing file once, then check all its fragment targets.
            key = (use.revision, target, use.fragment if text is not None else "")
            repairs.setdefault(key, set()).add(use.location)
    # Even an old citation can be used to support a present conclusion.
    inspect = uses if withdrawn else []
    exact = [u for u in inspect if u.fragment == withdrawn]
    return uses, repairs, inspect, exact
