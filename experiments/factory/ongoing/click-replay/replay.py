"""Optional local comparison. Executes pinned Flask and Click code in temporary copies."""
import argparse
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import intake


FLOOR = "9c6f4c8e1bb8670ce827c98559f57f6ee5935cd0"
BEFORE = "948d7a707a0abda8ce0a1b39ba87390f11ffcd5e"
AFTER = "0e0c00324a5af35f8995c7ff88df67b0f5594a58"
RELEASE = "219206a18666624072fdbb803901e5eb7ce575a1"
ORIGINAL = "ce08bc704e24c01582052f5c544fae181d08386f"
REPAIRED = "7522c4bcdb10449dc919e0ffbdebb92fe66822b5"
LATER = "b78b5a210bde49e7e04b62a2a4f453ca10e0048c"
MOVED = "a5f9742398c9429ef84ac8a57b0f3eb418394d9e"
TEST = "tests/test_cli.py"
MATCHES = ["test_no_command_echo_loading_error", "test_help_echo_loading_error",
           "test_help_echo_exception"]
CONTROL = "test_flaskgroup_app_context"


def extract(repo, directory, commit, *paths):
    archive = subprocess.check_output(
        ["git", "-C", repo, "--no-replace-objects", "archive", "--format=zip", commit, *paths],
        env=intake.git_env())
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        source.extractall(directory)


def run(flask, click, app, library, remove=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        extract(flask, tmp, app, "src/flask", TEST)
        extract(click, tmp, library, "src/click")
        if remove:
            path = root / TEST
            original = path.read_text(encoding="utf-8")
            if original.count("CliRunner(mix_stderr=False)") != 3:
                raise ValueError("Unexpected test input")
            path.write_text(original.replace("CliRunner(mix_stderr=False)", "CliRunner()"),
                            encoding="utf-8")
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT") if k in os.environ}
        env.update(PYTHONPATH=str(root / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                   PYTHONNOUSERSITE="1", HOME=tmp)
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
             "--junitxml=results.xml", *[TEST + "::" + t for t in MATCHES + [CONTROL]]],
            cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        xml = root / "results.xml"
        cases = ET.parse(xml).findall(".//testcase") if xml.exists() else []
        failures = {c.get("name"): c.find("failure").text for c in cases
                    if c.find("failure") is not None}
        reason = None
        if remove and library == FLOOR:
            reason = "ValueError: stderr not separately captured"
        elif not remove and app == ORIGINAL and library == AFTER:
            reason = "TypeError: CliRunner.__init__() got an unexpected keyword argument 'mix_stderr'"
        if (result.returncode != int(bool(reason))
                or sorted(c.get("name") for c in cases) != sorted(MATCHES + [CONTROL])
                or any(c.find("skipped") is not None or c.find("error") is not None for c in cases)
                or set(failures) != (set(MATCHES) if reason else set())
                or any(reason not in detail for detail in failures.values())):
            sys.stdout.buffer.write(result.stdout)
            raise SystemExit("Unexpected outcome for " + app + " with " + library)
        print(app[:7], "drop keyword" if remove else "as committed", library[:7],
              len(cases) - len(failures), "passed", reason or "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("flask")
    parser.add_argument("click")
    args = parser.parse_args()
    for app, remove, libraries in [
        (ORIGINAL, False, [BEFORE, AFTER, FLOOR]),
        (ORIGINAL, True, [AFTER, FLOOR]),
        (REPAIRED, False, [AFTER, FLOOR]),
        (LATER, False, [RELEASE, FLOOR]),
        (MOVED, False, [RELEASE, FLOOR]),
    ]:
        for library in libraries:
            run(args.flask, args.click, app, library, remove)
