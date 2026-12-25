"""Optional HTTPX replay. Runs pinned third-party code in a disposable directory."""
import argparse
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile


OLD = "609df7ecc0f7cb10a1c998aa9c269bba77337c5f"
NEW = "80960fa31918d7663c3f4c3ad61661cf0e80628f"
BEFORE = "8fa5daadb666940f5745a59fb66cf0576cb423c8"
AFTER = "05682e3204bd9b5c47508b97214ca6e91c2f031e"
PROXY = "tests/client/test_proxies.py"
CLIENT = "httpx/_client.py"


def edit(root, path, needle, replacement, count):
    file = root / path
    text = file.read_text(encoding="utf-8")
    if text.count(needle) != count:
        raise ValueError("Unexpected source at " + path)
    file.write_text(text.replace(needle, replacement, 1), encoding="utf-8")


def expected_assertion(case):
    name = case.get("name")
    if name.startswith("test_proxies_environ["):
        check = "assert transport == client._transport"
    elif name.startswith("test_scoped_exception["):
        check = "assert route is client._transport"
    else:
        check = "assert transport is client._transport"
    return check in (case.find("failure").text or "")


def run(repo, label, commit, total, failures=(), change=None):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        # Extract only the package and one test file, without project test configuration.
        archive = subprocess.check_output(
            ["git", "-C", repo, "--no-replace-objects", "archive", "--format=zip",
             commit, "httpx", PROXY],
            env={k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")})
        with zipfile.ZipFile(io.BytesIO(archive)) as source:
            source.extractall(root)
        if change:
            edit(root, *change)
        files = [PROXY]
        if commit in (OLD, NEW):
            shutil.copyfile(Path(__file__).with_name("check_routes.py"), root / "check_routes.py")
            files.append("check_routes.py")

        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT") if k in os.environ}
        env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONNOUSERSITE="1")
        result = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                 "--junitxml=results.xml", "-m", "not network", *files],
                                cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        xml = root / "results.xml"
        cases = ET.parse(xml).findall(".//testcase") if xml.exists() else []
        failed = [c for c in cases if c.find("failure") is not None]
        names = [c.get("name") for c in failed]
        if (result.returncode != int(bool(failures)) or len(cases) != total
                or sorted(names) != sorted(failures)
                or any(c.find("error") is not None or c.find("skipped") is not None for c in cases)
                or any(not expected_assertion(c) for c in failed)):
            sys.stdout.buffer.write(result.stdout)
            raise SystemExit("Unexpected outcome for " + label)
        print(label, total - len(failed), "passed, failures:", names)


def main(repo):
    exception = "test_scoped_exception[example.com]"
    original = "test_transport_for_request[http://example.com-proxies15-None]"
    interim = "test_transport_for_request[http://example.com-proxies14-None]"
    environment = [f"test_proxies_environ[Client-{url}-env{n}-None]" for n, url in (
        (3, "http://google.com"), (5, "http://127.0.0.1"), (8, "http://courses.mit.edu"),
        (10, "https://mit.edu.info"), (11, "https://mit.edu.info"), (14, "https://www.example1.com"),
    )]
    run(repo, "old", OLD, 78)
    run(repo, "old drops null entries in caller proxies", OLD, 78, [original, exception],
        (CLIENT, "new_proxies[str(key)] = proxy",
         "if proxy is not None: new_proxies[str(key)] = proxy", 1))
    run(repo, "before deletion", BEFORE, 67, [interim])
    run(repo, "after deletion", AFTER, 66)
    run(repo, "keep row and preserve None", BEFORE, 67, change=(
        PROXY, "key: httpx.HTTPTransport(proxy=value)",
        "key: None if value is None else httpx.HTTPTransport(proxy=value)", 2))
    run(repo, "new", NEW, 68)
    run(repo, "new drops null entries in caller mounts", NEW, 68, [exception],
        (CLIENT, "for key, transport in mounts.items()}",
         "for key, transport in mounts.items() if transport is not None}", 2))
    run(repo, "new skips null entries during lookup", NEW, 68, environment + [exception],
        (CLIENT, "if pattern.matches(url):",
         "if pattern.matches(url) and transport is not None:", 2))
    run(repo, "new drops null entries from the environment", NEW, 68, environment,
        (CLIENT, "for key, proxy in proxy_map.items()",
         "for key, proxy in proxy_map.items() if proxy is not None", 2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", help="Trusted local HTTPX history, including PR 3314")
    main(parser.parse_args().repo)
