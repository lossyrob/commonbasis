"""Exercise the private reader from Git through the browser in a disposable project."""
import argparse
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote

import observe

EVIDENCE = {
    "study": "research/study.py",
    "readings": "research/response #1.jsonl",
    "implementation": "./implementation.py",
    "unchanged": "unchanged.py",
    "external": "https://example.org/report",
}

# Inspect the rendered reader without calling the link builder or following external links.
PROBE = """
<script>
(() => {
const field = document.getElementById("find");
field.value = "Probe";
field.dispatchEvent(new Event("input"));
const dialog = document.getElementById("reader");
const page = document.getElementById("page");
const observed = Object.create(null);
let inline = null;
for (const entry of document.querySelectorAll("#results [data-open]")) {
  const key = entry.dataset.open;
  if (dialog.open || key in observed) {
    observed[key] = null;
    break;
  }
  const previous = page.querySelector("#readerTitle");
  entry.click();
  const title = page.querySelector("#readerTitle");
  const line = page.querySelector(".muteline");
  if (!dialog.open || !title || title === previous ||
      line?.firstChild?.nodeType !== Node.TEXT_NODE ||
      line.querySelectorAll(".tag").length > 1 || line.querySelectorAll("a[href]").length > 1) {
    observed[key] = null;
    break;
  }
  observed[key] = [
    line.firstChild.textContent.trim(),
    title.textContent.trim(),
    line.querySelector(".tag")?.textContent || "",
    line.querySelector("a[href]")?.href || ""
  ];
  if(key==="docs/design/Probe #12.md#detail"){
    inline=[...page.querySelectorAll(".prose p")].map(p=>
      [p.innerText.trim(), ...[...p.querySelectorAll("a")].map(a=>a.href)]);
  }
  document.getElementById("close").click();
}
history.replaceState(null,"","#history/1");
window.dispatchEvent(new Event("hashchange"));
const change = document.querySelector(".change");
if (change) change.open = true;
const before = change?.querySelector(".old")?.innerText || "";
const after = change?.querySelector(".new")?.innerText || "";
change?.querySelector('[data-open="task:route"]')?.click();
const wait = [...page.querySelectorAll("h3")].find(h=>h.textContent==="If you leave this for now");
const waiting = dialog.open && wait?.nextElementSibling?.innerText;
if(dialog.open)document.getElementById("close").click();
history.replaceState(null,"","#overview");
window.dispatchEvent(new Event("hashchange"));
const goal = document.querySelector('[data-open="goal:evidence"]');
const previous = page.querySelector("#readerTitle");
goal?.click();
const heading = page.querySelector("#readerTitle");
const evidence = dialog.open && heading !== previous && heading?.textContent === "Check evidence destinations"
  ? [...page.querySelectorAll(".rel")].map(row => {
    const marker = row.querySelector(".smallcode"), badge = row.querySelector(".tag");
    return [marker?.textContent || "", row.querySelector(".ref-name")?.innerText || "",
            badge?.innerText || "", row.href || "", row.querySelector(".ref-path")?.innerText || ""];
  })
  : null;
const result = document.createElement("pre");
result.id = "probe-result";
result.textContent = JSON.stringify([observed, before, after, waiting, evidence, inline]);
document.body.appendChild(result);
})();
</script>
"""


def decision(alternative):
    return dict(id="route", title="Route", source="desk.md", finish="Verify receipt",
                question="Does Blue qualify?", wait="Only Blue waits.",
                brief=dict(kind="later", summary="Route the order.", context="A new list.",
                           judgment="Determine scope.", recommendation="Check the rule.",
                           alternative=alternative, revisit="Old informational trigger."))


def fixture(root, *, evidence_saved=False):
    # Never inherit an enclosing repository's index or hooks.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

    def git(*args):
        return subprocess.check_output(["git", "-c", "user.name=Example", "-c",
                                        "user.email=a@example.org", "-c", "core.hooksPath=disabled",
                                        *args], cwd=root, env=env).decode().strip()

    git("init", "-q")
    # Two older queue frames with identical summaries and different alternatives.
    for turn, alternative in enumerate(["Hold all <orders>", "Hold only Blue"], 1):
        closed = dict(id="red", title="Red", source="desk.md", finish="Deliver", evidence="log.md")
        work = dict(turn=turn, scope=["red"], limit=1, next_limit=1, items=[closed, decision(alternative)])
        (root / "work.json").write_text(json.dumps(work), encoding="utf-8")
        (root / "NEXT.md").write_text(f"Plan {turn}", encoding="utf-8")
        git("add", "work.json", "NEXT.md")
        git("commit", "-qm", f"Plan {turn}")
    for path in ("implementation.py", "unchanged.py", "prose-only.py", "unrelated.py"):
        (root / path).write_text("# Saved evidence\n", encoding="utf-8")
    git("add", "implementation.py", "unchanged.py", "prose-only.py", "unrelated.py")
    git("commit", "-qm", "Save existing evidence")
    (root / "implementation.py").write_text("# Changed implementation\n", encoding="utf-8")
    (root / "research").mkdir()
    for key in ("study", "readings"):
        (root / EVIDENCE[key]).write_text("Pending evidence\n", encoding="utf-8")
    git("add", EVIDENCE["implementation"], EVIDENCE["study"], EVIDENCE["readings"])
    if evidence_saved:
        git("commit", "-qm", "Record evidence")
    expected = {}
    for folder, state in (("design", "saved"), ("intent", "staged"), ("iterations", "local")):
        directory = root / "docs" / folder
        directory.mkdir(parents=True)
        for name in ("Probe 12.md", "Probe #12.md"):
            note = directory / name
            # An example cannot claim the real heading's link or create another one.
            fence = "```" if name == "Probe 12.md" else "~~~~"
            links = ("[study](../../research/study.py)\n\n"
                     "[readings](../../research/response%20%231.jsonl)\n\n"
                     "[implementation](../../implementation.py#L1)\n\n"
                     "[unchanged](../../unchanged.py)\n\n"
                     "[external](https://example.org/report)\n\n")
            note.write_text(f"# Example\n\n{fence}md\n## Detail\n{fence}\n\n"
                            f"## Detail\n\n{links}", encoding="utf-8")
            path = note.relative_to(root).as_posix()
            if state != "local":
                git("add", path)
            for suffix in ("", "#detail"):
                expected[path + suffix] = (state, path, suffix)
        if state == "saved":
            git("commit", "-qm", "Record two notes", "--only", str(directory))
    return git("rev-parse", "HEAD"), expected


def read_browser(root, browser):
    # Supply observations and the plan. The Git state, reader and clicks are real.
    work = dict(project="project.json", items=[decision("Hold only Blue")])
    facts = {key: dict(source=path, status="unchanged", observed=key) for key, path in EVIDENCE.items()}
    row = dict(id="evidence", goal="Check evidence destinations", kind="Monitor", stale=[],
               assessment="Compare the labels and links.", action="", reopen="evidence changes.",
               refs=list(facts), intent=None)
    plan = dict(rows=[row], facts=facts, milestone="Reader fixture", record="study",
                update="Check the evidence.", order=[], reviews=[], outstanding=["route"], decisions=[])
    page = observe.build(root, work, dict(plan=plan, passages=[], untriaged=[]), "# Plan\n")
    target = root / "reader.html"
    target.write_text(page.replace("</body>", PROBE + "</body>"), encoding="utf-8")
    output = subprocess.check_output(
        [browser, "--headless", "--disable-background-networking", "--no-first-run",
         "--user-data-dir=" + str(root / "profile"), "--dump-dom", target.as_uri() + "#explore"],
        stderr=subprocess.PIPE, timeout=45).decode("utf-8")
    result = re.search(r'<pre id="probe-result">([^<]+)</pre>', output)
    if not result:
        raise ValueError("The browser returned no observation.")
    observed, before, after, wait, evidence, inline = json.loads(html.unescape(result[1]))
    if (before, after, wait) != ("Before Hold all <orders>", "After Hold only Blue", "Only Blue waits."):
        raise ValueError(f"Check the changed alternative and current wait. Saw {(before, after, wait)!r}")
    return observed, evidence, inline


def check(revision, expected, observed):
    if not expected or not isinstance(observed, dict) or observed.keys() != expected.keys():
        raise ValueError("The browser did not return the expected document and section headers.")
    errors = []
    wrong_labels = wrong_links = 0
    for key, (state, path, suffix) in expected.items():
        if (not isinstance(observed[key], list) or len(observed[key]) != 4
                or not all(isinstance(value, str) for value in observed[key])):
            raise ValueError(f"Incomplete observation for {key}")
        shown_path, title, label, link = observed[key]
        if shown_path != path or title != ("Detail" if suffix else "Example"):
            raise ValueError(f"Requested {key}, opened {shown_path} ({title})")
        wanted_label, wanted_link = "Local only", ""
        if state == "saved":
            wanted_label = ""
            wanted_link = f"https://github.com/lossyrob/simplex/blob/{revision}/{quote(path)}{suffix}"
        wrong_labels += label != wanted_label
        wrong_links += link != wanted_link
        if (label, link) != (wanted_label, wanted_link):
            errors.append(f"{state} {key} expected {(wanted_label, wanted_link)!r}, saw {(label, link)!r}")
    return wrong_labels, wrong_links, errors


def check_evidence(revision, observed, inline, *, saved):
    if not isinstance(observed, list) or len(observed) != len(EVIDENCE):
        raise ValueError("The browser did not open a commitment with all expected evidence.")
    if not isinstance(inline, list) or len(inline) != len(EVIDENCE):
        raise ValueError("The browser did not return the evidence cited in the note.")
    errors = []
    for (key, path), entry, paragraph in zip(EVIDENCE.items(), observed, inline):
        if not isinstance(entry, list) or len(entry) != 5 or entry[1] != key:
            raise ValueError(f"Incomplete commitment evidence for {key}: {entry!r}")
        label = ""
        url = path if key == "external" else (
            f"https://github.com/lossyrob/simplex/blob/{revision}/{quote(path.removeprefix('./'))}")
        if not saved:
            if key in ("study", "readings"):
                label, url = "Local only", ""
            elif key == "implementation":
                label = "Local edits · Base file"
        wanted = ["Observed", key, label, url, "" if key == "external" else path.removeprefix("./")]
        if entry != wanted:
            errors.append(f"{key}: expected {wanted!r}, saw {entry!r}")
        caption = " · ".join([key, label, wanted[-1]]) if label else key
        if key == "implementation" and saved:
            url += "#L1"
        expected = [caption, url] if url else [caption]
        if paragraph != expected:
            errors.append(f"note {key}: expected {expected!r}, saw {paragraph!r}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("browser", help="path to a local Chrome or Chromium executable")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory() as temp:
            errors = []
            for label, saved in (("pending", False), ("committed", True)):
                root = Path(temp).resolve() / label
                root.mkdir()
                revision, expected = fixture(root, evidence_saved=saved)
                observed, evidence, inline = read_browser(root, args.browser)
                wrong_labels, wrong_links, header_errors = check(revision, expected, observed)
                print(f"{label}: {len(expected)} headers checked, "
                      f"{wrong_labels} incorrect labels and {wrong_links} incorrect links.")
                errors.extend(header_errors)
                errors.extend(f"{label} {error}" for error in check_evidence(revision, evidence, inline, saved=saved))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Incomplete reader check. {exc}", file=sys.stderr)
        return 2
    print(f"Changed alternative and current wait matched. {2 * len(EVIDENCE)} commitment sources "
          f"and {2 * len(EVIDENCE)} inline references checked. "
          f"{len(errors)} discrepancies.")
    for error in errors:
        print(error)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
