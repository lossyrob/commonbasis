"""Bind the manual Mac build, notarization and native upgrade check to the same bytes."""

import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import uuid
import zipfile


IDENTIFIER = "com.lossyrob.simplex.cli"
CPU = {"aarch64-apple-darwin": 0x0100000C, "x86_64-apple-darwin": 0x01000007}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def output(name, value):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
        print(f"{name}={value}", file=stream)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def payload(directory, target, expected):
    """Inspect an artifact without running any part of it on the signing runner."""
    path = directory / "simplex"
    require(not directory.is_symlink() and list(directory.iterdir()) == [path]
            and not path.is_symlink() and path.is_file(), "expected only one regular simplex file")
    with path.open("rb") as stream:
        header = stream.read(32)
    # Thin, little-endian Mach-O 64, matching CPU and MH_EXECUTE.
    require(target in CPU and len(header) == 32
            and struct.unpack_from("<II4xI", header) == (0xFEEDFACF, CPU[target], 2),
            f"expected a native executable for {target}")
    require(digest(path) == expected, "artifact digest mismatch")
    path.chmod(0o755)  # GitHub artifact transfer drops execute bits.
    return path


def verify_signature(path, team):
    require(re.fullmatch(r"[A-Z0-9]{10}", team), "invalid Apple team")
    requirement = (
        f'identifier "{IDENTIFIER}" and anchor apple generic'
        ' and certificate 1[field.1.2.840.113635.100.6.2.6] exists'
        ' and certificate leaf[field.1.2.840.113635.100.6.1.13] exists'
        f' and certificate leaf[subject.OU] = "{team}"'
    )
    subprocess.run(["codesign", "--verify", "--strict", "--all-architectures",
                    "-R=" + requirement, path], check=True)
    details = subprocess.check_output(["codesign", "-dvvv", path],
                                      stderr=subprocess.STDOUT, text=True)
    require(f"Identifier={IDENTIFIER}" in details.splitlines()
            and f"TeamIdentifier={team}" in details.splitlines()
            and re.search(r"^Timestamp=\S", details, re.M)
            and re.search(r"^CodeDirectory .*flags=.*\bruntime\b", details, re.M),
            "expected Simplex Developer ID signature with timestamp and hardened runtime")


def accepted(result):
    submission = result["id"]
    require(str(uuid.UUID(submission)) == submission.lower(), "invalid notarization ID")
    require(result["status"] == "Accepted", f"notarization {submission} was not accepted")
    return {"id": submission, "status": result["status"]}


def client(exe, home, *args):
    # Exercise the requested spelling, including when a launcher is a symlink.
    return json.loads(subprocess.check_output([exe.absolute(), *args], cwd=home, timeout=60,
                                               env=dict(os.environ, SIMPLEX_HOME=home)))


def version(exe, home, commit, target, expected):
    info = client(exe, home, "version")
    require(info["format"] == 1 and info["tree"] == "clean" and info["commit"] == commit
            and info["target"] == target and info["build"] == expected
            and info["version"] and digest(exe) == expected, "unexpected Simplex build identity")
    return {key: info[key] for key in ("version", "commit", "tree", "target", "build")}


def install(exe, home):
    """Legacy builds may lack the second launcher only before the repository switch."""
    client(exe, home, "install")
    directory = Path(home) / "simplex-install/bin"
    legacy, new = directory / "simplex", directory / "commonbasis"
    if os.path.lexists(new):
        return (legacy, new)
    require(os.environ.get("GITHUB_REPOSITORY") != "lossyrob/commonbasis",
            "missing managed commonbasis launcher after the repository switch")
    return (legacy,)


def prove(base, candidate, commit, target, before, after):
    """Run only in the credential-free packaging job or a local unsigned rehearsal."""
    require(before != after, "upgrade needs two distinct builds")
    with tempfile.TemporaryDirectory() as home:
        old = version(base, home, commit, target, before)
        new = version(candidate, home, commit, target, after)
        require(old["version"] == new["version"], "version mismatch after signing")
        launchers = install(base, home)
        check_selection(launchers, home, old, None)
        client(launchers[0], home, "upgrade", "--from", candidate.resolve())
        check_selection(launchers, home, new, before)
        client(launchers[-1], home, "rollback")
        check_selection(launchers, home, old, after)
        return new, len(launchers) == 2


def check_selection(launchers, home, expected, previous):
    for launcher in launchers:
        info = client(launcher, home, "version")
        selection = info.get("install")
        require(all(info.get(key) == value for key, value in expected.items())
                and selection and selection["current"] == expected["build"]
                and selection["previous"] == previous, f"wrong installed selection for {launcher.name}")


def archive(destination, path, receipt, *, dual):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == receipt["build"], "packaged bytes changed")
    names = ("simplex", "commonbasis") if dual else ("simplex",)
    with tarfile.open(destination, "x:gz") as package:
        files = dict.fromkeys(names, data)
        files["simplex.sha256"] = f'{receipt["build"]}  simplex\n'.encode()
        files["receipt.json"] = (json.dumps(receipt, indent=2) + "\n").encode()
        for name, content in files.items():
            member = tarfile.TarInfo(name)
            member.mode = 0o755 if name in names else 0o644
            member.size = len(content)
            package.addfile(member, io.BytesIO(content))
    with tarfile.open(destination) as package:
        for name in names:
            member = package.getmember(name)
            require(member.isreg() and member.mode == 0o755 and package.extractfile(member).read() == data,
                    f"unexpected packaged executable: {name}")


def main(operation):
    env = os.environ
    target = env["TARGET"]
    unsigned = Path("unsigned")
    signed = Path("signed")
    if operation == "build":
        before = digest(unsigned / "simplex")
        exe = payload(unsigned, target, before)
        with tempfile.TemporaryDirectory() as home:
            build = version(exe, home, env["GITHUB_SHA"], target, before)
            check_selection(install(exe, home), home, build, None)
        output("digest", before)
    elif operation == "stage":
        exe = payload(unsigned, target, env["UNSIGNED_DIGEST"])
        signed.mkdir()
        shutil.copy(exe, signed / "simplex")
    elif operation == "verify":
        exe = signed / "simplex"
        verify_signature(exe, env["APPLE_TEAM_ID"])
        with zipfile.ZipFile("submission.zip", "x") as submission:
            submission.write(exe, "simplex")
            output("digest", hashlib.sha256(submission.read("simplex")).hexdigest())
        output("team", env["APPLE_TEAM_ID"])
    elif operation == "notary":
        result = json.loads((Path(env["RUNNER_TEMP"]) / "notary.json").read_bytes())
        output("notarization", json.dumps(accepted(result)))
    elif operation == "package":
        before, after = env["UNSIGNED_DIGEST"], env["SIGNED_DIGEST"]
        base = payload(unsigned, target, before)
        candidate = payload(signed, target, after)
        team = env["APPLE_TEAM_ID"]
        verify_signature(candidate, team)
        result = accepted(json.loads(env["NOTARIZATION"]))
        receipt, dual = prove(base, candidate, env["GITHUB_SHA"], target, before, after)
        receipt.update(team=team, identifier=IDENTIFIER, notarization=result,
                       run_id=env["GITHUB_RUN_ID"], run_attempt=env["GITHUB_RUN_ATTEMPT"])
        archive(Path("simplex.tar.gz"), candidate, receipt, dual=dual)
    else:
        raise ValueError(operation)


if __name__ == "__main__":
    main(*sys.argv[1:])
