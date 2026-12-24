"""Recheck one vetted local Jupyter Server tree, without starting a server.

This imports the supplied source tree. Use a clean local environment with
the test dependencies and check the tree against the study record first.
"""
import asyncio
import inspect
import json
import os
from pathlib import Path
import sys
import tempfile


class Response:
    def set_header(self, *args):
        pass

    def finish(self, payload):
        self.body = json.loads(payload)


def render(handlers, model, content):
    target = Response()
    handlers.validate_model(model, expect_content=content)
    handlers.ContentsHandler._finish_model(target, model, location=False)
    return target.body


def sample_tree(d):
    (d / "set").mkdir()
    (d / "set" / "visible").touch()
    (d / "set" / ".hidden").touch()
    (d / "set" / "ignored.pyc").touch()
    os.mkfifo(d / "set" / "special")
    (d / "wide").mkdir()
    for i in range(6):
        folder = d / "wide" / str(i)
        folder.mkdir()
        (folder / "child.txt").touch()
    (d / "set" / "child").mkdir()
    (d / "set" / "child" / "example.txt").touch()


async def measure(source, root):
    sys.path.insert(0, str(source))
    from jupyter_server.services.contents import filemanager as fm, handlers
    for mod in [fm, handlers]:
        if source not in Path(mod.__file__).resolve().parents:
            raise RuntimeError("Loaded a different Jupyter Server tree")

    seen = []

    def audit(event, args):
        if event == "os.listdir" and isinstance(args[0], (str, Path)):
            path = Path(args[0])
            if root in path.parents:
                seen.append(path.relative_to(root).as_posix())
        if event in {"socket.connect", "socket.bind", "socket.getaddrinfo", "subprocess.Popen"}:
            raise RuntimeError(event)

    sys.addaudithook(audit)
    result = []
    for kind in [fm.FileContentsManager, fm.AsyncFileContentsManager]:
        manager = kind(root_dir=str(root))
        has_switch = "count_directory_items" in manager.traits()
        if has_switch and manager.count_directory_items:
            raise ValueError("Expected default off")
        for opt in ([False, True] if has_switch else [False]):
            if opt:
                manager.count_directory_items = True
            for path, content in [("set", False), ("set", True), ("set/visible", False),
                                  ("wide", False), ("wide", True)]:
                seen.clear()
                model = manager.get(path, content=content)
                if inspect.isawaitable(model):
                    model = await model
                raw = render(handlers, model, content)
                row = dict(manager=kind.__name__, opt_in=opt, path=path,
                           content=content, calls=sorted(seen),
                           count=raw.get("item_count", "absent"))
                if content:
                    row["entries"] = sorted(o["name"] for o in raw["content"])
                elif path == "set":
                    legacy = dict(model)
                    legacy.pop("item_count", None)
                    row["without_field"] = render(handlers, legacy, False).get("item_count", "absent")
                result.append(row)
    return result


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        fixture = Path(tmp).resolve()
        sample_tree(fixture)
        rows = asyncio.run(measure(Path(sys.argv[1]).resolve(), fixture))
        print(json.dumps(rows, sort_keys=True))
