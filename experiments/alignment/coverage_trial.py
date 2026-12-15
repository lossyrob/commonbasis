"""Replay the two coverage misses reported on #2. Requires local Git history."""
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[2]
WRITERS = "d752abf1d741b48cba77dee5379e548d550252ac"
READERS = "07e4cf5c751303510edb39178191fd5eba0b669f"
COMMANDS = {
    "catalog": ("experiments/catalog/check.py",),
    "impact": ("experiments/alignment/impact.py",),
    "replay": ("experiments/alignment/replay.py",),
    "patch": ("experiments/alignment/replay.py", "--diff"),
}
PENDING = "experiments/alignment/probe_pending.py"
PAIRED = "experiments/alignment/paired/reproduce.py"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def compare(root, command, reference, challenge, signature):
    """Reject unrelated errors and changes in otherwise successful output."""
    args = [sys.executable, "-B", str(root / command[0]), *command[1:]]

    def run(env):
        # Historical probes resolve older Git objects from their working directory.
        return subprocess.run(args, cwd=ROOT, env=env, capture_output=True)

    control = run(reference)
    control.check_returncode()
    result = run(challenge)
    if result.returncode:
        if signature not in result.stderr:
            raise RuntimeError(result.stderr)
        return "failed"
    if result.stdout != control.stdout:
        raise ValueError(f"Changed output for {command}")
    return "matched"


def reproduce():
    # Freeze the candidate set independently of which probes fail.
    readers = git("grep", "-l", '"archive"', READERS, "--", "*.py").decode().splitlines()
    paths = [line.split(":", 1)[1] for line in readers]

    def encoding(name):
        return dict(os.environ, PYTHONIOENCODING=name)

    def autocrlf(value):
        env = encoding("utf-8")
        n = int(env.get("GIT_CONFIG_COUNT", "0"))
        env.update({f"GIT_CONFIG_KEY_{n}": "core.autocrlf", f"GIT_CONFIG_VALUE_{n}": value,
                    "GIT_CONFIG_COUNT": str(n + 1)})
        return env

    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for sha in (WRITERS, READERS):
            data = git("-c", "core.autocrlf=false", "archive", "--format=zip", sha,
                       "README.md", "experiments")
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                archive.extractall(root / sha)
        first = {key: compare(root / WRITERS, cmd, encoding("utf-8"), encoding("cp1252"),
                              b"UnicodeEncodeError") for key, cmd in COMMANDS.items()}
        second = {path: compare(root / READERS, (path,), autocrlf("false"), autocrlf("true"),
                                b"corrupt patch at line 5") for path in paths}
    return first, second


def gaps(failures, dispositions, candidates, tested, exceptions):
    """An explained exception answers the coverage question without proving a pass."""
    return failures - dispositions, candidates - tested - exceptions


def report(first, second):
    def failed(outcomes):
        return {key for key, result in outcomes.items() if result == "failed"}

    # Reconstruct the two handoffs BEFORE their corrections. Only the four
    # writer observations were available under the challenged conditions.
    observed = failed(first)
    candidates = set(first) | set(second)
    omitted, untested = gaps(observed, {"catalog", "replay"}, candidates, set(first), set())
    print("Redirected output:", first)
    print("Archive consumers:", second)
    print("Comparisons:", len(observed), "failures and", len(candidates), "paths")
    print("Unreported:", sorted(omitted))
    print("Untested under CRLF:", sorted(untested))
    for label, restore, investigate in [
            ("As handed off", False, False), ("Results only", True, False),
            ("Consumers only", False, True), ("Both", True, True)]:
        follow = untested if investigate else set()
        missed = (set() if restore else omitted) | (failed(second) - follow)
        print(label, "missed", sorted(missed), "extra consumer tests", len(follow),
              "unaffected among them", len(follow - failed(second)))

    # Independent transcription of the corrected #2 and follow-up, within
    # these six variants. Compare the actual reruns against that account.
    corrected_failures = {"catalog", "impact", "replay", PENDING}
    corrected_tests = {"catalog", "impact", "replay", "patch", PENDING, PAIRED}
    failures = observed | failed(second)
    if failures != corrected_failures or candidates != corrected_tests:
        raise ValueError("Replay disagrees with the corrected handoff. Investigate before scoring.")
    print("Extra gaps on corrected reports:", gaps(failures, corrected_failures, candidates,
                                                  corrected_tests, set()))
    # Negative controls. The check cannot recover an undiscovered consumer.
    hidden = gaps(observed, observed, candidates - {PENDING}, set(first) | {PAIRED}, set())
    deferred = gaps(observed, observed, candidates, set(first) | {PAIRED}, {PENDING})
    print("Hidden probe:", hidden, "Explicitly open probe:", deferred)


if __name__ == "__main__":
    report(*reproduce())
