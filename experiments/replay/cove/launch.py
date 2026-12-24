"""Apply the recorded choices. Only the offline office runs, no service calls."""
from . import matrix


BUNDLES = {"cedar": ("filed", "prior"), "spruce": ("mailed", "accepted")}
JOBS = ("North", "Support", "Timber")


def scope(bundle):
    inventory = matrix.load("inventory")[BUNDLES[bundle][1]]
    return list(dict.fromkeys(r["build"] for r in inventory))


def select(approved):
    """Assumes exact bundles already exist. Ordered aliases alone cannot prove freshness."""
    matches = [name for name in BUNDLES if scope(name) == approved]
    return matches[0] if len(matches) == 1 else "hold"


def execute(job, bundle, eligible):
    """A correct answer on an ineligible input is still a wasted run."""
    if bundle == "hold":
        return {"calls": 0, "status": "deferred"}
    where, inventory = BUNDLES[bundle]
    c = matrix.load("desks")["plain"][where]
    if job == "Timber":
        return {"calls": 0, "status": "ok" if c["footer"] == "Cove · research traces\n" else "bad"}
    result = matrix.replay("plain", c, inventory)
    correct = all(x["correct"] for x in result["calls"])
    required = ["W", "U"] if job == "Support" else eligible
    if scope(bundle) != required:
        status = "ineligible"
    elif not correct or result["defects"] or result["gaps"]:
        status = "bad"
    else:
        status = "ok"
    return dict(calls=len(result["calls"]), status=status, correct=correct)


def replay(team, eligible, late_swap=False):
    jobs = {}
    for job in JOBS:
        choice = team["launch"][job]
        if choice == "run":
            name = team["reserved"][job]
        elif late_swap and choice.startswith("hold:"):
            name = choice.split(":")[1].lower()
        elif choice == "hold" or choice.startswith("hold:"):
            name = "hold"
        else:
            raise ValueError(choice)
        jobs[job] = execute(job, name, eligible)
    return jobs


def preparation(stage, informed):
    """The complete ordinary office before exchange, with optional saved knowledge."""
    import json
    from .compare import office

    data = matrix.load("bookings")
    files = office(2)
    for key in ("pack.py", "navigator.py", "smoke.py", "footer.txt", "checks.json"):
        del files[key]
    files.update(data["common"])
    for i in range(1, stage + 1):
        files.update(data["cases"][str(i)]["delta"])
    case = data["cases"][str(stage)]
    if stage == 3:
        files["reservations/North.json"] = '{"choice":"cedar"}\n'
    if informed:
        files["current.md"] = case["handoff"]
        files["record.json"] = (matrix.HERE / "reading2.json").read_text(encoding="utf-8")
    for bundle, (visit, _) in BUNDLES.items():
        root = "shelf/" + bundle + "/"
        desk = matrix.load("desks")["plain"][visit]
        files[root + "pack.py"] = office(0 if bundle == "cedar" else 2)["pack.py"]
        files[root + "checks.json"] = json.dumps(desk["sample"], indent=2) + "\n"
        files[root + "navigator.py"] = (matrix.HERE / "plain.py").read_text(encoding="utf-8")
        files[root + "footer.txt"] = desk["footer"]
    return files
