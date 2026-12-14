"""Crank 34. Replay one partial assessment and a late answer in disposable copies."""
from dataclasses import dataclass, replace
from hashlib import sha256
import json

from opening_rehearsal import REPLAY, copy_at_pause, original_check, replace_once, run, simulate
from uncovered import CASES, apply_edits, check_catalog, check_delivery, review_text

# Judgments in this simulation are supplied by the author. No keyword determines a verdict.
NOTE = ("Keep “compact”. Still open — does the README consistently describe the catalog "
        "observations as invented? Check experiments/catalog/README.md.\n")
SOURCE = "experiments/catalog/README.md"


def neighborhood(text):
    lines = text.splitlines(True)
    i, = [i for i, line in enumerate(lines) if line.startswith("The [catalog experiment]")]
    return "".join(lines[i-3:i+4])


def digest(text):
    return sha256(text.encode()).hexdigest()


@dataclass(frozen=True)
class Review:
    """One review of this README. The two pending catalog proposals live elsewhere."""
    seen: str
    partial: str = ""
    pending: bool = False

    def notice(self, text):
        if self.seen == text:
            return self, ("", "")
        change, whole = review_text(self.seen, text)
        check_delivery(self.seen, text, change)
        return replace(self, seen=text, pending=True), (self.partial + change, self.partial + whole)

    def receive(self, reviewed, clear, key):
        if key(reviewed) != key(self.seen):
            return self
        return replace(self, pending=not clear, partial="" if clear else self.partial)


def run_path(base, first, second, last, wanted, show=False):
    state, a = Review(base).notice(first)
    assert state.pending
    state = replace(state, partial=NOTE)  # a reviewer accepts style alone
    retry, empty = state.notice(first)
    assert retry == state and retry.pending and empty == ("", "")
    # The new wording addresses the omission. Its positive review is still in transit.
    state, b = retry.notice(second)
    assert state.pending and state.partial == NOTE
    state, c = state.notice(last)
    assert state.pending and state.partial == NOTE
    # Replay identical delivery under three independent rules for applying the answer.
    keys = (lambda _: "README.md", neighborhood, digest)
    outcomes = [state.receive(second, True, f) for f in keys]
    clears = [not s.pending for s in outcomes]
    protected = outcomes[-1]
    assert protected.pending == (second != last)
    assert protected.partial == (NOTE if protected.pending else "")
    assert state.partial == NOTE  # the old assessment remains available
    assert protected.receive(second, True, digest) == protected
    assert protected.notice(last) == (protected, ("", ""))
    # Once a current reviewer has assessed the change, a repeated old answer
    # must not overwrite the current assessment. Verdicts here are scripted.
    final = protected.receive(last, wanted, digest)
    assert final.pending == (not wanted)
    assert final.receive(second, True, digest) == final
    assert final.partial == (NOTE if final.pending else "")
    assert final.notice(last) == (final, ("", ""))
    costs = [sum(len(packet[i].encode()) for packet in (a, b, c)) for i in range(2)]
    if show:
        print("Displayed bytes per delivery", [(len(x.encode()), len(y.encode()))
                                               for x, y in (a, empty, b, c)])
        print("Last request before the late reply\n" + c[0])
    return clears, costs


def trial():
    with copy_at_pause() as root:
        simulate(root)
        path = root / "README.md"
        base = path.read_text(encoding="utf-8")
        source = (root / SOURCE).read_bytes()
        assert b"uses invented evidence" in source
        history = original_check(root)
        prior = json.loads(run(root, REPLAY))
        first = apply_edits(base, CASES["mixed"])
        second = replace_once(first, "uses observations", "uses invented observations")
        direct = replace_once(second, "invented observations", "production observations")
        distant = replace_once(second, "## Start with a failure",
                               "The catalog observations came from a live deployment.\n\n## Start with a failure")
        harmless = apply_edits(second, ["adjacent"])
        assert neighborhood(second) == neighborhood(distant) == neighborhood(harmless)
        assert neighborhood(second) != neighborhood(direct)
        for text in (first, second, direct, distant, harmless):
            assert "a compact Boolean model" in text
            path.write_bytes(text.encode())
            check_catalog(root, prior, history)
            assert (root / SOURCE).read_bytes() == source
        # Each ending restarts the in-memory state. Costs include the shared prefix each time.
        endings = [
            ("unchanged", second, True,  [True, True, True]),
            ("same line", direct, False, [True, False, False]),
            ("elsewhere", distant, False, [True, True, False]),
            ("heading", harmless, True, [True, True, False]),
        ]
        print("Apply late clearance by file name, seven lines, full text. Display bytes by changes, full.")
        for name, last, wanted, expected in endings:
            clears, costs = run_path(base, first, second, last, wanted, show=(name == "elsewhere"))
            assert clears == expected
            print(name, clears, costs)
        print("Partial note bytes", len(NOTE.encode()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    trial()
