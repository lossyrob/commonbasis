"""Exercise the real CLI with a synthetic az and disposable TLS PostgreSQL."""

import json
import os
from pathlib import Path
import subprocess
import tempfile

from operations import binary
from postgres import disposable_server


def fake_cli(directory):
    args = "account get-access-token --resource-type oss-rdbms --query accessToken --output json --only-show-errors"
    if os.name == "nt":
        script = directory / "az.cmd"
        checks = "".join(f'if not "%~{n}"=="{arg}" exit /b 2\n'
                         for n, arg in enumerate(args.split(), 1))
        script.write_text("@echo off\n" + checks + (
            'echo called>>"%PROBE_LOG%"\n'
            'echo %PROBE_VALUE% 1>&2\n'
            'if "%PROBE_MODE%"=="fail" exit /b 7\n'
            'if "%PROBE_MODE%"=="bad" (echo %PROBE_VALUE%) else (echo "%PROBE_VALUE%")\n'
        ), encoding="ascii")
    else:
        script = directory / "az"
        script.write_text(f'''#!/bin/sh
test "$*" = "{args}" || exit 2
echo called >>"$PROBE_LOG"
echo "$PROBE_VALUE" >&2
case "$PROBE_MODE" in
  fail) exit 7 ;;
  bad) echo "$PROBE_VALUE" ;;
  *) printf '"%s"\\n' "$PROBE_VALUE" ;;
esac
''', encoding="ascii")
        script.chmod(0o700)


def exercise(exe, root, server):
    _, settings, ca = server
    ip_url = settings["SIMPLEX_TEST_PG_URL"]
    url = ip_url.replace("127.0.0.1", "localhost")
    value = settings["SIMPLEX_PG_PASSWORD"]
    tools = root / "fake cli"
    tools.mkdir()
    log = root / "calls"
    # Never inherit a real CLI search path, sign-in, profile or password.
    env = {k: os.environ[k] for k in ("SystemRoot", "TEMP", "TMP") if k in os.environ}
    env.update(PATH=str(tools), AZURE_CONFIG_DIR=str(root / "unused"), SIMPLEX_HOME=str(root),
               PROBE_LOG=str(log), PROBE_VALUE=value, SIMPLEX_PG_PASSWORD="not-the-token")

    def run(*args, error=None, **extra):
        p = subprocess.run([exe, *args], cwd=root, env={**env, **extra}, stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=30)
        if value.encode() in p.stdout + p.stderr:
            raise AssertionError("synthetic credential exposed")
        if error:
            assert p.returncode and not p.stdout and error.encode() in p.stderr, error
            return
        assert p.returncode == 0, "unexpected CLI failure"
        return json.loads(p.stdout)

    run("backend", "add", "lab", "--postgres", url, "--entra", "--ca-cert", ca)
    run("backend", "default", "lab")
    run("backend", "add", "untrusted", "--postgres", url, "--entra")
    run("backend", "add", "wrong-host", "--postgres", ip_url, "--entra", "--ca-cert", ca)
    run("backend", "add", "legacy", "--postgres", url, "--ca-cert", ca)
    run("backend", "add", "bad", "--postgres", url, "--entra", "--password-env", "TEST",
        error="cannot be used")
    run("backend", "add", "bad", "--entra", "--credential-stdin", error="cannot be used")
    run("backend", "add", "bad", "--postgres", url + "?sslmode=disable", "--entra", error="without password")
    run("migrate", error="Azure CLI (az) on PATH", SIMPLEX_PG_PASSWORD=value)
    fake_cli(tools)
    assert run("backend", "list")["default"] == "lab"
    run("backend", "forget-credential", "lab", error="Entra")
    run("--backend", "local", "project", "show", "missing", error="no local store")
    assert not log.exists()
    run("migrate", PROBE_MODE="fail", SIMPLEX_PG_PASSWORD=value, error="sign-in")
    run("migrate", PROBE_MODE="bad", error="invalid Entra token")
    run("migrate", PROBE_VALUE="", error="malformed Entra token")
    run("migrate")
    project = run("project", "create", "cold")
    assert run("project", "show", project["id"]) == project
    run("--backend", "untrusted", "project", "show", project["id"], error="cannot connect")
    run("--backend", "wrong-host", "project", "show", project["id"], error="cannot connect")
    run("project", "show", project["id"], PROBE_VALUE="wrong", SIMPLEX_PG_PASSWORD=value,
        error="cannot connect")
    assert run("project", "show", project["id"], SIMPLEX_BACKEND="legacy", SIMPLEX_PG_PASSWORD=value) == project
    assert run("--backend", "lab", "--project", project["id"], "view", SIMPLEX_BACKEND="legacy")["project"] == project["id"]
    assert len(log.read_text().splitlines()) == 10
    assert not (root / "simplex.sqlite").exists()
    for file in root.rglob("*"):
        if file.is_file():
            assert value.encode() not in file.read_bytes(), "synthetic credential persisted"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="simplex-entra-") as tmp, disposable_server(dns_only=True) as server:
        exercise(binary("release"), Path(tmp), server)
    print("Verified synthetic Azure CLI selection, TLS, cold reads, redaction and failure isolation")
