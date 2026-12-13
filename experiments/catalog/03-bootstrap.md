# Can an operator trust the next handoff?

Working note 03 · First persistent question · Open

**What we want to learn.** Can a fresh agent discover that new information threatens an existing conclusion, do the investigation it can, and return only the consequential choice to the person accountable for it?

Rob's direction is to keep a human accountable for interpreting intent and accepting risk while reducing what the operator has to do. The trial below is a proposal. It grants no authority to change release scope or accept risk.

## What happened

The [previous note](02-propagation.md) proposed a second enrollment path. I tried it against the [synthetic catalog](catalog.json). The original inventory says A and B are the whole population. Another observation at the same snapshot says at least one enabled server lies outside that set.

| Question | Result |
|---|---|
| Does the fleet conclusion follow from the original premises? | Yes |
| Does appending the observation alone change the answer? | No. The check reads a fixed list. |
| What if the check sees both inventory claims? | Conflict |
| If the old claim of completeness loses standing, is fleet coverage established? | Open |
| Does the available evidence still establish delivery to A and B? | Yes |

The [checker](check.py) answers the question it was given. A persistent question also needs a way to notice relevant evidence outside its previous inputs. A potential challenge should trigger review. Blindly adding every record would mix mutually exclusive scenarios and unrelated evidence.

## Proposed first trial

Give a fresh session this directory and a new finding without telling it which check to edit. Have it identify the affected conclusion, preserve both sources and recover what remains established. Include a control observation from another snapshot. Check whether the session can explain why that control cannot directly settle the question at this snapshot. Replay the same finding to check for duplicate work.

The agent can compare the source populations, timing and definitions. If those settle membership under existing intent, report the result. If the sources reveal an enrollment class the preview promise never addressed, bring the operator the choice below.

> **Does the preview commitment include servers enrolled through the second path?** If it does, we need to identify and check them. Limiting the commitment to A and B would narrow the promise and require an explicit scope decision. Delivery to A and B remains established in either case.

Record the answer, who made it, where it applies and what should reopen it. Keep evidence about the servers separate from any decision to proceed. A fresh session should be able to recover both without the chat. Measure missed challenges, unnecessary interruptions and operator time. This trial has not yet been run across sessions.

## Reproduce the finding

Run the following from this directory. It changes only an in-memory copy.

```sh
python3 -B - <<'PY'
from check import check, load

model = load()
cases = {case["id"]: case for case in model["checks"]}

def answer(name, include_new=False):
    case = cases[name]
    use = case["use"] + (["second_path"] if include_new else [])
    return check(model, dict(case, use=use))["status"]

print("Original fleet", answer("closed"))
model["records"]["second_path"] = {
    "kind": "observation", "scope": dict(model["scopes"]["preview"]),
    "source": "Synthetic second enrollment path", "expr": "extra"
}
print("After recording", answer("closed"))
print("After including both claims", answer("closed", True))
print("Without relying on the first inventory", answer("fleet", True))
print("Original pair", answer("pair"))
PY
```
