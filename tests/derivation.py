"""Set up an ordinary workstream in a disposable CommonBasis project."""

import argparse
from functools import partial
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "tools" / "derivation"


def prepare(home, run, proposal, reviewed=False, name="derivation", *, prerequisites=None):
    project = run("project", "create", name)["id"]
    dest = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", dest]
    write = partial(run, *args)
    path = home / "work.json"

    def record(action, source, reason):
        entry = dict(by="maintainer", reason=reason, action=action)
        payload = dict(basis=write("view")["pin"], entry=entry, source=source, revision="fixture-1")
        path.write_text(json.dumps(payload), encoding="utf-8")
        return write("workstream", "--record", path, "--request", str(uuid.uuid4()))

    if reviewed:
        links = []
        if prerequisites is not None:
            statement = "A package is built before local dispatch."
            seed = write("note", statement, "--source", "build")["receipt"]
            dependency = dict(project=project, base=0, claim=dict(id="package", kind="condition",
                              text=statement, scope="Build"), holds="This workflow", reason=statement,
                              unknown="Other builds", next="Verify build order.",
                              inputs=[dict(receipt=seed, disposition="incorporated", reason=statement)],
                              evidence=[dict(source="build", revision="1", passage=statement, sha256="auto")])
            path.write_text(json.dumps(dependency), encoding="utf-8")
            write("publish", path, "--digest", write("preview", path)["digest"])
            links.append(dict(target="package", revision=1, kind="depends_on", reason="Needs a package."))
            prerequisites.append(seed)
        statement = "The launcher path applies to both clients."
        note = write("note", statement, "--source", "local")
        draft = dict(project=project, base=len(links), claim=dict(id="dispatch", kind="condition",
                     text=statement, scope="Step 8", links=links), holds="Pinned clients", reason=statement,
                     unknown="Other clients", next="Verify dispatch.",
                     inputs=[dict(receipt=note["receipt"], disposition="incorporated", reason=statement)],
                     evidence=[dict(source="guide", revision="1", passage=statement, sha256="auto")])
        path.write_text(json.dumps(draft), encoding="utf-8")
        write("publish", path, "--digest", write("preview", path)["digest"])
        guide, = [c for c in proposal["checks"] if c["id"] == "guide"]
        guide["claims"] = ["dispatch"]

    response = record(proposal, "guide", "Verify the question under the owner's selected rule.")
    args += ["--proposal", str(response["event"]), "--receipt", response["receipt"]]
    return args, record, write


def verify(home, exe, writer, backend="local", password=None):
    args, record, write = prepare(home, writer, json.loads((EXAMPLE / "proposal.json").read_bytes()), reviewed=True)
    env = dict(os.environ, SIMPLEX_HOME=str(home))
    if password:
        env["SIMPLEX_PG_PASSWORD"] = password

    def inspect(model, pin, *extra, error=None, inventory="tools/investigation/p13.json", summary=False):
        result = subprocess.run(
            [sys.executable, "-B", "reason.py", model, inventory,
             "--library", EXAMPLE / "launcher.json", "--client", exe, "--backend", backend,
             *args, "--at", pin, *([] if summary else ["--json"]), *extra],
            cwd=ROOT, env=dict(env, PYTHONIOENCODING="cp1252") if summary else env,
            capture_output=True, timeout=90)
        if error:
            assert result.returncode and not result.stdout and error.encode() in result.stderr, result.stderr
            return
        assert result.returncode == 0, result.stderr
        return result.stdout.decode("utf-8") if summary else json.loads(result.stdout)

    base = EXAMPLE / "guide.json"
    objection = EXAMPLE / "objection.json"
    pin = write("view")["pin"]
    initial = inspect(base, pin)
    assert initial["checks"]["guide"]["owed"] == []
    assert initial["checks"]["joint"]["goal"]["state"] == "excluded"
    saved = home / "prior.json"
    saved.write_text(json.dumps(initial), encoding="utf-8")
    changed = inspect(base, pin, "--change", objection, "--before", saved)
    assert changed["checks"]["guide"]["changes"]["now_owed"] == ["guide"]
    assert changed["checks"]["either"]["owed"] == changed["checks"]["windows"]["owed"] == []
    assert changed["reconciliation"]["consumers"]["handoff"]["unproven"] == ["guide", "handoff"]
    assert inspect(base, pin) == initial
    assert pin == write("view")["pin"]
    inspect(base, pin, "--receipt", str(uuid.uuid4()), error="wrong proposal receipt")
    # Reopen an observed downstream check without editing its prior report.
    for key in ("guide", "handoff"):
        record(dict(kind="assess", proposal=int(args[5]), check=key, state="observed",
                    next="Recheck on move"), "citation", "Read the original guidance.")
    held = write("view")["pin"]
    old = inspect(base, held)
    assert old["checks"]["handoff"]["owed"] == []
    saved.write_text(json.dumps(old), encoding="utf-8")
    moved = ["--change", EXAMPLE / "current.json", "--before", saved]
    policy = ["--policy", EXAMPLE / "material.json"]
    # Redirected Windows text output must handle both fixed and supplied Unicode.
    unicode_use = home / "unicode.json"
    unicode_use.write_text(json.dumps({"checks": {"guide": {"next": "検証 Δ"}}}), encoding="utf-8")
    output = inspect(base, held, *moved, "--change", objection, *policy, "--check", "guide",
                     "--change", unicode_use, summary=True)
    assert "→ inspect" in output and "検証 Δ" in output and "conditional" in output
    after = inspect(base, held, *moved, "--change", objection, *policy)
    guide = after["checks"]["guide"]
    assert "moved" in guide["signals"] and guide["priority"]["attention"] == "inspect"
    assert after["checks"]["windows"]["priority"]["attention"] == "keep"
    assert after["checks"]["either"]["priority"]["attention"] == "keep"
    assert after["checks"]["handoff"]["changes"]["now_owed"] == ["guide"]
    assert after["workstream"] == old["workstream"]
    assert inspect(base, held, *moved, "--source", guide["use"]["source"])["matched"] == ["guide", "handoff"]
    shared = inspect(base, held, *moved, "--change", objection, "--change", EXAMPLE / "shared.json", *policy)
    assert shared["replaced_challenges"] == [dict(change=3, previous=json.loads(objection.read_bytes())["challenges"])]
    assert shared["checks"]["windows"]["owed"] == ["windows"]
    assert shared["checks"]["either"]["owed"] == ["either"]
    assert inspect(base, held) == old
    limited = home / "limited.json"
    data = json.loads((ROOT / "tools" / "investigation" / "p13.json").read_bytes())
    cited = guide["use"]["cite"]
    row = data["records"][cited]
    row["claims"]["98b62d9-local"].remove("installed")
    row["unknown"] = {"installed": "Binding withheld"}
    limited.write_text(json.dumps(data), encoding="utf-8")
    partial_read = inspect(base, held, *policy, inventory=limited)
    assert partial_read["checks"]["guide"]["citation"]["state"] == "unknown"
    assert partial_read["reconciliation"]["consumers"]["both"]["unproven"] == ["both"]
    assert partial_read["reconciliation"]["consumers"]["either"]["unproven"] == []
    row.pop("unknown")
    row["claims"]["98b62d9-local"].append("installed")
    row["claims"]["other"] = ["!installed"]
    data["sources"]["other"] = "Opposing account"
    limited.write_text(json.dumps(data), encoding="utf-8")
    conflict = inspect(base, held, *policy, inventory=limited)
    assert conflict["checks"]["guide"]["citation"]["state"] == "conflict"
    assert conflict["reconciliation"]["consumers"]["windows"]["unproven"] == []

    # A real v1 prompt, including provenance and differing report scopes.
    def report(state):
        return record(dict(kind="assess", proposal=int(args[5]), check="windows", state=state,
                           next="Recheck Windows"), "client", "Exercise the installed client.")

    first = report("observed")
    source = "98b62d9-local"
    path = home / "scopes.json"

    def amend(**data):
        path.write_text(json.dumps(data), encoding="utf-8")
        return ["--change", path]

    # A separately revised example can cite Windows for a general goal.
    # Switching intent to both still needs Linux. Neither edits the original.
    windows = dict(cite="52483285344/1/162363137023/8/verify", citation="windows-installed-v1",
                   source="hypothetical/general", revision="2")
    changed_use = amend(checks={"guide": windows})
    changed = inspect(base, held, *moved, *changed_use, "--change", objection, *policy)
    assert changed["checks"]["guide"]["owed"] == []
    assert changed["checks"]["guide"]["priority"]["attention"] == "inspect"
    assert "citation_changed" in changed["checks"]["guide"]["signals"]
    assert "verdict_changed" not in changed["checks"]["guide"]["signals"]
    both_use = amend(checks={"guide": dict(windows, goal="both-v1")})
    required = inspect(base, held, *moved, *both_use, "--change", objection, *policy)
    assert required["checks"]["guide"]["citation"]["state"] == "supported"
    assert required["reconciliation"]["consumers"]["handoff"]["unproven"] == ["guide"]
    unknown = amend(challenges=[dict(unknown=True, atom="installed", reason="Scope withheld")])
    uncertain = inspect(base, held, *unknown, *policy)["checks"]
    assert all("applicability" in uncertain[k]["signals"] for k in ("guide", "windows"))
    assert inspect(base, held) == old

    origin = amend(origins={source: dict(atom="installed", receipt=first["receipt"])})
    clean = write("view")["pin"]
    assert inspect(base, clean, *origin)["checks"]["guide"]["owed"] == []
    second = report("observed")
    both = write("view")["pin"]
    scopes = {r["receipt"]: "windows" for r in (first, second)}
    same = amend(report_scopes=scopes)
    default = inspect(base, both, *same)
    selected = inspect(base, both, *same, *policy)
    assert default["workstream"] == selected["workstream"]
    assert default["reconciliation"] == selected["reconciliation"]
    assert default["checks"]["windows"]["priority"]["attention"] == "inspect"
    assert selected["checks"]["windows"]["priority"]["attention"] == "keep"
    assert inspect(base, both, *same) == default
    scopes[second["receipt"]] = "other"
    split = inspect(base, both, *amend(report_scopes=scopes), *policy)["checks"]["windows"]
    assert split["reports"] == "different_scope" and split["priority"]["attention"] == "inspect"
    scopes[second["receipt"]] = "windows"
    scopes[report("contradicted")["receipt"]] = "windows"
    late = write("view")["pin"]
    contrary = inspect(base, late, *amend(report_scopes=scopes), *policy)["checks"]["windows"]
    assert contrary["reports"] == "contradict" and contrary["priority"]["attention"] == "inspect"
    # A premise mapped to an earlier single report now needs rechecking.
    origin = amend(origins={source: dict(atom="installed", receipt=first["receipt"])})
    assert inspect(base, late, *origin)["checks"]["guide"]["owed"] == ["guide"]
    assert inspect(base, clean, *origin)["checks"]["guide"]["owed"] == []
    write("note", "Check platform", "--challenges", first["receipt"])
    disputed = inspect(base, write("view")["pin"], *policy)["checks"]["windows"]
    assert "dispute" in disputed["signals"] and disputed["priority"]["attention"] == "inspect"

    reviewed = amend(origins={source: dict(atom="installed", claim="dispatch", review=1)})
    known = inspect(base, pin, *reviewed)
    assert known["checks"]["guide"]["owed"] == []
    receipt = known["workstream"]["records"]["dispatch"]["change"]["inputs"][0]["receipt"]
    write("note", "Check common dispatch", "--challenges", receipt)
    later = inspect(base, write("view")["pin"], *reviewed)
    assert later["checks"]["guide"]["owed"] == ["guide"]
    assert later["reconciliation"]["consumers"]["windows"]["unproven"] == ["windows"]
    assert "claim" in later["checks"]["guide"]["signals"]
    assert inspect(base, pin) == initial
    routes(home, exe, writer, env, backend)


def routes(home, exe, writer, env, backend):
    folder = EXAMPLE / "routes"
    for name, affected in [("ranking", "winner"), ("guidance", "comparison")]:
        proposal = json.loads((folder / (name + "-proposal.json")).read_bytes())
        args, _, write = prepare(home, writer, proposal, name="derivation-" + name)
        pin = write("view")["pin"]

        def read(data, *extra):
            proc = subprocess.run(
                [sys.executable, "-B", "reason.py", folder / (name + ".json"), data,
                 "--library", folder / "rules.json", "--client", exe, "--backend", backend,
                 *args, "--at", pin, "--json", *extra], cwd=ROOT, env=env,
                capture_output=True, timeout=90)
            assert proc.returncode == 0, proc.stderr
            return json.loads(proc.stdout)

        full = folder / "inputs.json"
        changed = json.loads(full.read_bytes())
        for key in ("e2", "e4", "e31", "e32"):
            changed["attributes"][key]["position"] = "6"
        cut = home / "cut.json"
        cut.write_text(json.dumps(changed), encoding="utf-8")
        prior = home / "baseline.json"
        policy = ["--policy", EXAMPLE / "material.json"]
        first = read(full, *policy)
        prior.write_text(json.dumps(first), encoding="utf-8")
        after = read(cut, "--before", prior, *policy)
        raw = read(cut, "--before", prior)
        assert raw["reconciliation"] == after["reconciliation"]
        assert first["workstream"] == raw["workstream"] == after["workstream"]
        assert all(not c["owed"] for c in first["checks"].values())
        assert [k for k, c in after["checks"].items() if c["owed"]] == [affected]
        assert [k for k, c in after["checks"].items() if c["priority"]["attention"] == "inspect"] == [affected]
        assert after["checks"][affected]["goal"]["state"] == "excluded"
        questioned = read(full, "--change", folder / "question-exact.json", *policy)
        owed = [k for k, c in questioned["checks"].items() if c["owed"]]
        assert owed == (["winner"] if name == "ranking" else [])
        assert read(full, *policy) == first


if __name__ == "__main__":
    import operations

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--proposal", type=Path, default=EXAMPLE / "proposal.json")
    opts = parser.parse_args()
    if not opts.client.is_absolute() or not opts.client.is_file():
        parser.error("give an absolute path to a trusted executable")
    if not opts.home.is_absolute() or opts.home.exists():
        parser.error("give an absolute new directory")
    opts.home.mkdir()
    command, _, writer = prepare(opts.home, operations.client(opts.home, opts.client),
                                 json.loads(opts.proposal.read_bytes()))
    print(json.dumps(["--client", str(opts.client), "--backend", "local",
                      *command, "--at", writer("view")["pin"]]))
