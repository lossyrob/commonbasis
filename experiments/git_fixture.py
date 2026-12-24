"""Keep temporary Git repositories local to one unittest case."""

import os
from unittest.mock import patch

from experiments.factory.ongoing.intake import git_env


def isolate_git(case):
    # cwd alone cannot override a caller's Git directory, index or worktree.
    # Cover nested commands that read the fixture as well as those creating it.
    sandbox = patch.dict(os.environ, git_env(), clear=True)
    sandbox.start()
    case.addCleanup(sandbox.stop)
