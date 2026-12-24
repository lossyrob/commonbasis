import asyncio
import inspect
import os
import tempfile
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from jupyter_server.services.contents import filemanager as fm


async def observe(manager_type, root):
    cm = manager_type(root_dir=str(root))
    listdir = os.listdir
    paths = Counter()

    def tracked(path):
        paths[Path(path).relative_to(root).as_posix()] += 1
        return listdir(path)

    for content in (False, True):
        paths.clear()
        with patch.object(fm.os, 'listdir', side_effect=tracked):
            model = cm.get('', content=content)
            if inspect.isawaitable(model):
                model = await model
        summary = [(item['name'], item.get('item_count')) for item in model['content'] or []]
        print(manager_type.__name__, content, model.get('item_count'), sorted(summary), dict(paths))


async def main():
    with tempfile.TemporaryDirectory(dir='../scratch') as path:
        root = Path(path).resolve()
        (root / 'subdir').mkdir()
        for item in ('visible.txt', '.hidden', 'ignored.pyc', 'subdir/child.txt'):
            (root / item).touch()
        os.mkfifo(root / 'special')
        for manager_type in (fm.FileContentsManager, fm.AsyncFileContentsManager):
            await observe(manager_type, root)


asyncio.run(main())
