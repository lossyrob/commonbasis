"""A changed driver, two layers of reliance and a separate pending connection."""
from functools import partial
import json
from pathlib import Path
import sys
import uuid


def prepare(home, run):
    project = run("project", "create", "impact")["id"]
    dest = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", dest]
    write = partial(run, *args)
    path = home / "impact.json"
    pin = lambda: write("view")["pin"]
    source = "tests/postgres.py"
    report = write("note", "Ordinary tests skip this handoff", "--source", source,
                   "--revision", "driver-v1")

    def publish(base, claim, evidence, text, links, inputs=None, **extra):
        draft = dict(project=project, base=base, claim=dict(id=claim, text=text, scope="Linux",
                     links=links, **extra), inputs=inputs or [dict(receipt=write("note", text)["receipt"],
                     disposition="incorporated", reason="Reviewed the condition")],
                     reason="Check release conditions", holds="Other builds have their own tests",
                     unknown="Check current workflow", next="Locate the independent run before merge",
                     evidence=[dict(source=evidence, revision="v1", passage=text, sha256="auto")])
        path.write_text(json.dumps(draft), encoding="utf-8")
        write("publish", path, "--digest", write("preview", path)["digest"])

    def link(kind, target, revision, reason):
        return dict(kind=kind, target=target, revision=revision, reason=reason)

    publish(0, "restore", "agreements", "Restore over TLS must be exercised", [], kind="condition")
    publish(1, "driver", source, "Select the ignored test",
            [link("checks", "restore", 1, "Only this driver selects the separate test")],
            [dict(receipt=report["receipt"], disposition="incorporated", reason="Use this check")],
            kind="proof")
    publish(2, "ship", "release-plan", "Decide on the release candidate",
            [link("depends_on", "restore", 1, "Requires an independent recovery run")],
            kind="work", owner="release lead", wait="Before candidate freeze")
    publish(3, "archive", "past", "Archive old timings",
            [link("mentions", "restore", 1, "Historical comparison")], kind="work")

    def add(kind, **extra):
        draft = dict(source="work/ship", revision="design1", basis=pin(),
                     entry=dict(by="operator", reason="Compare the proof", action=dict(kind=kind, **extra)))
        path.write_text(json.dumps(draft), encoding="utf-8")
        return write("workstream", "--record", path, "--request", str(uuid.uuid4()))["event"]

    def check(key, **extra):
        return dict(id=key, consumer="maintainer", outcome="Verify " + key,
                    verify="Check the original run", **extra)

    p = add("proposal", intent="Prepare the release", checks=[
        check("qualify", claims=["ship"]), check("deliver", requires=["qualify"]), check("unrelated")])
    adopt = add("adopt", proposal=p, discretion="Compare", escalate="Release")
    assessed = add("assess", proposal=p, check="qualify", state="observed", next="Revisit if coverage changes")
    before = pin()
    suggestion = write("relate", report["receipt"], "Rollout relies on this driver. Recheck if the job moves.",
                       "--source", "workflow.yml")
    suggested = pin()
    objection = write("note", "New job might only package", "--challenges", suggestion["receipt"])
    questioned = pin()
    return args, dict(project=project, source=source, proposal=p, adoption=adopt,
                      receipt=report["receipt"], assessed=assessed, before=before,
                      suggestion=suggestion["receipt"], suggested=suggested,
                      objection=objection["event"], questioned=questioned)


if __name__ == "__main__":
    import operations

    binary = Path(sys.argv[1]).resolve(strict=True)
    home = Path(sys.argv[2]).resolve()
    home.mkdir()
    print(json.dumps(prepare(home, operations.client(home, binary))[1]))
