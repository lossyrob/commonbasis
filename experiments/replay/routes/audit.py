"""Recompute routes from the two saved Notebook readings. No live sources."""
from collections import Counter
import json
from pathlib import Path


def capture():
    return json.loads(Path(__file__).with_name("capture.json").read_bytes())


def addresses(event, strategy):
    if strategy == "exact":
        return {event["url"]}
    if strategy == "parent":
        return {event["parent"]}
    if strategy == "mentions":
        return {event["parent"], *event["links"]}
    if strategy == "body":
        return {event["parent"], *(event["body"] or [])}
    raise ValueError(strategy)


def measure(events, prior, strategy):
    """One pin, one visit per unique locator, one trace per selected claim."""
    results = {**prior["lookups"], **prior["contrast"]}
    calls = Counter()
    hits = set()
    for i, event in enumerate(events["arrivals"]):
        for url in addresses(event, strategy):
            calls[url] += 1
            hits.update((i, key) for key in results[url][0])
    claims = {key for _, key in hits}
    ratings = {(r["index"], r["claim"]): r["strength"] for r in events["ratings"]}
    return hits, Counter(
        selected=len(hits),
        material=sum(ratings.get(p) == "material" for p in hits),
        possible=sum(ratings.get(p) == "possible" for p in hits),
        queries=len(calls),
        query_bytes=sum(results[url][1] for url in calls),
        uncached=sum(calls.values()),
        uncached_bytes=sum(n * results[url][1] for url, n in calls.items()),
        traces=len(claims),
        trace_bytes=sum(prior["trace_bytes"][key] for key in claims),
    )


if __name__ == "__main__":
    first, second = capture()
    for name, visits in [
        ("as dated", [(first, first), (second, second)]),
        ("stale second", [(second, first)]),
        ("hindsight first", [(first, second)]),
    ]:
        for route in ("exact", "parent", "mentions", "body"):
            counts = Counter()
            for events, prior in visits:
                counts.update(measure(events, prior, route)[1])
            print(name, route, dict(counts))
