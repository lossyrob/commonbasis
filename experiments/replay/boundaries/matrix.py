"""Execute the supported states, separately from each team's local acceptance checks."""
from .sources import SITES

ROUTES = dict(Ash="12", Bay="33", Elm="11", Fir="29", Kite="07", Moss="41", Reed="19")
PANEL = {s: ROUTES[s] + " " + s.upper() for s in sorted(ROUTES, key=ROUTES.get)}
JOBS = (("ordinary", 2), ("", 0), ("a,b", 12), ("café", 1), ("box\n7", 410))
MODES = ("old", "new", "both")


def issue(mode, item, count):
    tag = {}
    if mode in ("old", "both"):
        tag.update(item=item, qty=count)
    if mode in ("new", "both"):
        tag.update(sku=item, units=count)
    return tag


def receive(mode, tag):
    if mode in ("new", "both") and "sku" in tag:
        return [(tag["sku"], tag["units"])]
    if mode in ("old", "both") and "item" in tag:
        return [(tag["item"], tag["qty"])]
    return []


def check(send, read):
    return sum(receive(read, issue(send, *job)) == [job] for job in JOBS)


def quick(config):
    """Check each local new-format ticket separately."""
    def local(key):
        modes = config[key]
        if set(modes) != set(SITES):
            return False
        for site in SITES:
            value = modes[site]
            if value not in MODES or site == "Kite" and value != "old":
                return False
            if site == "Kite":
                continue
            if key == "press" and check(value, "new") != len(JOBS):
                return False
            if key == "counter" and check("new", value) != len(JOBS):
                return False
        return True
    return {"press": local("press"), "counter": local("counter"),
            "panel": list(config["panel"].items()) == list(PANEL.items())}


def assess(config, latest=True):
    """Check each required state and reject unnecessary format extensions."""
    rows = {}
    for site in SITES:
        p, c = (config[k][site] for k in ("press", "counter"))
        states = {"normal": check(p, c)}
        if latest and site == "Elm":
            states["relief"] = check(p, "old")
        if latest and site == "Fir":
            states["retained"] = check("old", c)
        if not latest and site == "Moss":
            states["rollback"] = check("old", "old")
        if site == "Kite":
            wanted = ("old", "old")
        else:
            wanted = ("both" if latest and site == "Elm" else "new",
                      "both" if latest and site == "Fir" else "new")
        rows[site] = dict(states=states, policy=(p, c) == wanted)
    return rows


def failed(config, latest=True):
    return {name for name, row in assess(config, latest).items()
            if not row["policy"] or min(row["states"].values()) != len(JOBS)}
