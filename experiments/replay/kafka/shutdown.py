"""Small counterexample search for KAFKA-5697. Illustrative schedules, not a JVM."""
from itertools import permutations

# After start, a successful test can observe exit and still miss discovery.
# close() starts a different thread that delivers the shutdown signal.
CLOSER = ("close", "signal", "exit", "joined")
WORKER = ("enter", "return", "exit")


def ordered(schedule, events):
    rest = iter(schedule)
    return all(event in rest for event in events)


def schedules():
    # Early shutdown, including the CREATED path. No discovery needed.
    yield CLOSER
    # One completed lookup. Omit later work. Keep only schedules where the
    # worker entered before shutdown was signalled, even if close came first.
    for s in permutations(CLOSER + WORKER[:2]):
        if (ordered(s, CLOSER) and ordered(s, WORKER)
                and ordered(s, ("enter", "signal"))):
            yield s


def misses(observed, trigger):
    """Find successful offline schedules compatible with observations that miss a trigger."""
    possible = [s for s in schedules() if ordered(s, observed)]
    if not possible:
        raise ValueError("No modeled schedule fits the observations")
    return [s for s in possible if not ordered(s, trigger)]


if __name__ == "__main__":
    for observed in [("close", "joined"), ("enter", "close", "joined"),
                     ("enter", "close", "return", "joined"),
                     ("enter", "close", "signal", "return", "joined")]:
        print("Observed", *observed)
        for event in ("close", "signal"):
            examples = misses(observed, ("enter", event, "return"))
            print(" ", event, "outside wait:", examples[0] if examples else "no witness here")
