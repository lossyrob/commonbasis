"""Opt-in macOS Keychain or Windows Credential Manager test. Only temporary homes and synthetic URIs."""

from contextlib import ExitStack
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from operations import binary
from postgres import disposable_server


def exercise(home, first, second):
    exe = binary("debug")
    servers = (first, second)
    endpoints = [env["SIMPLEX_TEST_PG_URL"] for _, env, _ in servers]
    passwords = [env["SIMPLEX_PG_PASSWORD"] for _, env, _ in servers]
    uris = [url.replace("postgres@", f"postgres:{pwd}@") for url, pwd in zip(endpoints, passwords)]
    protected = [s.encode() for s in passwords + uris]

    def check_redaction(data):
        if any(value in data for value in protected):
            raise AssertionError("synthetic credential exposed")

    def invoke(*args, root=home, uri=None, error=None, **overrides):
        env = {key: os.environ[key] for key in ("SystemRoot", "PATH", "TEMP", "TMP") if key in os.environ}
        env.update(SIMPLEX_HOME=str(root), SIMPLEX_PG_PASSWORD="not-a-managed-credential")
        env.update(overrides)
        result = subprocess.run([exe, *args], cwd=root, env=env, capture_output=True, timeout=30,
                                input=(uri + "\r\n").encode() if uri is not None else b"")
        check_redaction(result.stdout + result.stderr)
        if error:
            assert result.returncode and not result.stdout and error.encode() in result.stderr, error
        else:
            assert result.returncode == 0, "unexpected CLI failure during synthetic credential test"
            return json.loads(result.stdout)

    def show(**env):
        return invoke("project", "show", "same-name", **env)["id"]

    def forget(name, root):
        if name not in invoke("backend", "list", root=root)["postgres"]:
            return
        invoke("backend", "forget-credential", name, root=root)
        invoke("--backend", name, "project", "show", "same-name", root=root, error="credential missing")

    with ExitStack() as cleanup:
        def add(name, uri, ca, root=home):
            args = ["backend", "add", name, "--credential-stdin"]
            if ca:
                args.extend(["--ca-cert", ca])
            cleanup.callback(forget, name, root)
            invoke(*args, root=root, uri=uri)

        cleanup.callback(forget, "bad", home)
        for invalid in (uris[0] + "?sslmode=disable", uris[0] + "\n" + uris[1],
                        uris[0] + "?password=other", endpoints[0], uris[0] + "#fragment"):
            invoke("backend", "add", "bad", "--credential-stdin", uri=invalid, error="PostgreSQL")
        assert not (home / "config.toml").exists()
        add("lab", uris[0] + "?sslmode=verify-full", first[2])
        add("LAB", uris[1], second[2])
        assert invoke("backend", "list")["default"] == "local"
        projects = []
        for name in ("lab", "LAB"):
            invoke("--backend", name, "migrate")
            projects.append(invoke("--backend", name, "project", "create", "same-name")["id"])
        assert projects[0] != projects[1]
        invoke("backend", "default", "lab")
        assert show() == projects[0]
        if sys.platform == "darwin":
            for _ in range(2):
                assert invoke("--unattended-keychain", "project", "show", "same-name")["id"] == projects[0]
        assert show(SIMPLEX_BACKEND="LAB") == projects[1]
        assert invoke("--backend", "lab", "project", "show", "same-name",
                      SIMPLEX_BACKEND="LAB")["id"] == projects[0]
        add("wrong-ca", uris[0], second[2])
        invoke("--backend", "wrong-ca", "project", "show", "same-name", error="cannot connect")

        config = home / "config.toml"
        before = config.read_bytes()
        check_redaction(before)
        assert b"postgresql://" not in before and b"password_env" not in before
        reference = b"macos_credential" if sys.platform == "darwin" else b"windows_credential"
        assert before.count(reference) == 3
        invoke("backend", "rotate", "lab", error="--credential-stdin")
        invoke("backend", "add", "lab", "--credential-stdin", uri=uris[1], error="already exists")
        invoke("backend", "rotate", "lab", "--credential-stdin",
               uri=uris[1] + "?sslmode=disable", error="verify-full")
        boundary = uris[0].replace(passwords[0], "x" * (1280 - len(uris[0]) + len(passwords[0])))
        invoke("backend", "rotate", "wrong-ca", "--credential-stdin", uri=boundary)
        invoke("backend", "rotate", "wrong-ca", "--credential-stdin", uri=boundary + "x",
               error="1280 UTF-16")
        invoke("backend", "rotate", "lab", "--credential-stdin", uri=uris[0] + "x" * 1280,
               error="1280 UTF-16")
        assert show() == projects[0]
        bad = uris[0].replace(passwords[0], passwords[1])
        invoke("backend", "rotate", "lab", "--credential-stdin", uri=bad)
        invoke("project", "show", "same-name", error="cannot connect", SIMPLEX_PG_PASSWORD=passwords[0])
        assert show(SIMPLEX_BACKEND="LAB") == projects[1]
        invoke("backend", "forget-credential", "lab")
        if sys.platform == "darwin":
            invoke("--unattended-keychain", "project", "show", "same-name",
                   error="credential missing", SIMPLEX_PG_PASSWORD=passwords[0])
        invoke("project", "show", "same-name", error="credential missing", SIMPLEX_PG_PASSWORD=passwords[0])
        assert show(SIMPLEX_BACKEND="LAB") == projects[1]
        encoded = uris[0].replace(passwords[0], f"%{ord(passwords[0][0]):02X}" + passwords[0][1:])
        protected.append(encoded.encode())
        invoke("backend", "rotate", "lab", "--credential-stdin", uri=encoded)
        assert config.read_bytes() == before and show() == projects[0]
        invoke("backend", "add", "automation", "--postgres", endpoints[1], "--ca-cert", second[2],
               "--password-env", "SIMPLEX_TEST_PASSWORD")
        assert show(SIMPLEX_BACKEND="automation", SIMPLEX_TEST_PASSWORD=passwords[1]) == projects[1]
        assert show() == projects[0]

        copy = home / "copied"
        copy.mkdir()
        shutil.copyfile(config, copy / "config.toml")
        if sys.platform == "darwin":
            invoke("--unattended-keychain", "project", "show", "same-name",
                   root=copy, error="credential missing")
        invoke("project", "show", "same-name", root=copy, error="credential missing")
        invoke("backend", "forget-credential", "lab", root=copy, error="credential missing")
        assert show() == projects[0]
        assert not (home / "simplex.sqlite").exists()

        legacy = home / "legacy"
        legacy.mkdir()
        invoke("backend", "add", "lab", "--postgres", endpoints[0], "--ca-cert", first[2],
               "--password-env", "SIMPLEX_TEST_PASSWORD", root=legacy)
        assert show(root=legacy, SIMPLEX_BACKEND="lab", SIMPLEX_TEST_PASSWORD=passwords[0]) == projects[0]
        invoke("backend", "forget-credential", "lab", root=legacy, error="environment variable")
        for container, _, _ in servers:
            dump = subprocess.check_output(["docker", "exec", container, "pg_dump", "-U", "postgres", "postgres"])
            check_redaction(dump)
        for file in home.rglob("*"):
            if file.is_file():
                check_redaction(file.read_bytes())


def main():
    if os.name != "nt" and sys.platform != "darwin":
        raise SystemExit("macOS Keychain or Windows Credential Manager required")
    with tempfile.TemporaryDirectory(prefix="simplex-profiles-") as tmp, \
            disposable_server() as first, disposable_server() as second:
        exercise(Path(tmp), first, second)
    print("Verified independent managed profiles, TLS, rotation, redaction, compatibility and cleanup")


if __name__ == "__main__":
    main()
