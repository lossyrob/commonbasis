"""Make independent disposable receiving projects. No answers or existing homes."""
import argparse
import os
from pathlib import Path
from unittest.mock import patch

import knowledge
import operations
import basis
import upkeep
import upkeep_case
import inquiry_case
from test_support import recovery, WEST, OBJECTION


def sample(exe, home, case):
    home.mkdir(mode=0o700)
    exe = exe.resolve(strict=True)
    run = operations.client(home, exe)
    run("migrate")
    if case == "service":
        project = run("project", "create", "service")["id"]
        dest = run("--project", project, "destination")["destination"]
        host = basis.Host(exe, "local", project, dest, journal=home, reporter="recorder")
        first = upkeep.contribute(host, upkeep_case.OBSERVATION)
        meaning = dict(upkeep_case.OBSERVATION, kind="interpretation", refs=[first["receipt"]],
                       proposition="Backup recovery could explain V4.", conditions=["wall"],
                       scope="West", rivals=["Startup download"], check="Confirm isolation.")
        upkeep.contribute(host, meaning)
        upkeep.contribute(host, upkeep_case.OBJECTION)
        (home / "restore.log").write_text("r8\n\n\n\n\n\n\nWest shows V4 policy.\n", encoding="utf8")
        (home / "network.log").write_text("n5\n\n\n\nFirewall active after initialization.\n", encoding="utf8")
    else:
        _, host, write, _ = knowledge.fixture(home, exe, run, "local")
        a = write("note", "Compare the manifest with the invocation.", "--source", "guide/launch")
        b = write("note", "Which invocation?", "--challenges", a["receipt"])
        write("note", "Inspect the installed entry.", "--corroborates", b["receipt"])
        run_id = upkeep.execution_id(WEST)
        # A read-only specialist receives an existing project. No B operation
        # or contribution grant is used on this path.
        write("note", "West recovery exercise", "--source", "recovery/record")
        assert host.dispatch(upkeep.finding(OBJECTION))["delivery"] == "received"
        directory = home / "private"
        directory.mkdir(mode=0o700)
        view = inquiry_case.grant(host, str(directory), "sample")
        view["queries"]["west"] = dict(sql="SELECT event FROM knowledge WHERE execution_id=:id ORDER BY event",
                                      params={"id": run_id}, key=["event"], scope=recovery())
        (home / "view.json").write_bytes(basis.encode(view))
    basis.pack(home / "reader.pyz")
    print(host.project, host.destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["investigation", "service"])
    parser.add_argument("exe", type=Path)
    parser.add_argument("home", type=Path)
    args = parser.parse_args()
    with patch.dict(os.environ, {k: v for k, v in os.environ.items()
                                if not k.startswith(("SIMPLEX_", "COMMONBASIS_"))}, clear=True):
        os.environ["SIMPLEX_HOME"] = str(args.home.absolute())
        sample(args.exe, args.home.absolute(), args.case)
