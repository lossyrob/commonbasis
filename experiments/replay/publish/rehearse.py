"""Rebuild the publication sequence in a fresh local SQLite store with a trusted CLI."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

if __package__:
    from .office import LATER
else:
    from office import LATER


def exercise(executable, initial, directory):
    env = {"PATH": os.environ["PATH"], "SIMPLEX_HOME": str(directory), "HOME": str(directory)}
    if "SystemRoot" in os.environ:
        env["SystemRoot"] = os.environ["SystemRoot"]
    prefix = [str(executable), "--backend", "local"]

    def call(*args):
        result = subprocess.run([*prefix, *args], cwd=directory, env=env,
                                capture_output=True, timeout=30, check=True)
        return json.loads(result.stdout)

    project = call("project", "create", "Bulletins")["id"]
    prefix.extend(["--project", project])
    prefix.extend(["--expect-destination", call("destination")["destination"]])

    def note(text, source, version, *relation):
        return call("note", text, "--source", source, "--revision", str(version),
                    *relation)["receipt"]

    def item(base, label, kind, text, receipt, link=None):
        claim = dict(id=label, text=text, kind=kind, scope="bulletins")
        if link:
            edge, target, revision = link
            claim["links"] = [dict(kind=edge, target=target, revision=revision,
                                   reason="Required by the distribution contract.")]
        return dict(project=project, base=base, claim=claim, holds=text,
                    reason="Inspected signed order or recorded local test.",
                    unknown="Later orders or binaries.",
                    next="Check the supported readers and current binary before the cut.",
                    inputs=[dict(receipt=receipt, disposition="incorporated",
                                 reason="Source checked at this version.")],
                    evidence=[dict(source=label, revision=str(base + 1), passage=text, sha256="auto")])

    receipts = {}
    for i, area in enumerate(("North", "South")):
        text = "Order D11. " + area + " uses v8 stations."
        if area == "North":
            text += " Lake also serves v7 under its separate museum obligation."
        receipt = receipts[area] = note(text, "D11.txt", 11)
        obj = item(i, area.lower(), "condition", text, receipt)
        path = directory / "record.json"
        path.write_text(json.dumps(obj), encoding="utf-8")
        call("publish", path, "--digest", call("preview", path)["digest"])

    entries = []
    for name in ("Ice", "Lake", "Ridge"):
        proof = name.lower() + "-smoke"
        text = initial[name]["qa"].strip()
        condition, version = ("south", 2) if name == "Ridge" else ("north", 1)
        receipt = note(text, name + "/QA.md", 1)
        entries.append(item(len(entries) + 2, proof, "proof", text, receipt,
                            ("checks", condition, version)))
        plan = "Queue " + name + " candidate if the submitted writer meets the distribution agreement."
        receipt = note(plan, name + "/task.md", 1)
        base = len(entries) + 2
        entries.append(item(base, name.lower() + "-send", "work", plan, receipt,
                            ("depends_on", proof, base)))

    path = directory / "set.json"
    path.write_text(json.dumps(entries), encoding="utf-8")
    preview = call("preview-set", path)
    correction = note(LATER.strip(), "D12.txt", 12, "--corrects", receipts["North"])
    updated = call("preview-set", path)
    call("publish-set", path, "--digest", preview["digest"])
    view = call("view")
    print("Preview cutoffs", preview["through"], updated["through"])
    print("Same digest", preview["digest"] == updated["digest"])
    print("Result", view["revision"], view["through"])
    for name in ("ice-send", "ice-smoke", "lake-smoke", "ridge-smoke"):
        result = call("trace", name, "--at", view["pin"])
        print(name, sorted(result["records"]), "correction present",
              correction in json.dumps(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("simplex", type=Path, help="Path to a trusted local binary")
    args = parser.parse_args()
    data = json.loads(Path(__file__).with_name("work.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        exercise(args.simplex.resolve(strict=True), data["initial"], Path(folder))


if __name__ == "__main__":
    main()
