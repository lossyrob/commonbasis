"""Bounded, nonrecursive relations over attributed observations. No I/O."""

from itertools import product
import re

from compare import fields, index, inventory, names, require, text
from investigate import digest
import evidence as accounts


def sequence(items):
    require(isinstance(items, list), "expected a list")
    return items


def identifiers(items):
    values = [text(v) for v in sequence(items)]
    require(len(set(values)) == len(values), "duplicate identity")
    return values


# Keep a proof for each sufficient route, irrespective of the number of
# reporters. All other attempts stay in the explanation, including exclusions.
def leaf(state, key, **details):
    return dict(state=state, proofs=[[key]] if state == "supported" else [], **details)


def combine(op, children, budget):
    states = {c["state"] for c in children}
    decisive = "excluded" if op == "all" else "supported"
    neutral = "supported" if op == "all" else "excluded"
    if decisive in states:
        state = decisive
    else:
        # Diagnostic precedence only. The children retain simultaneous gaps.
        order = ["untranslated", "applicability", "conflict", "unknown", "conditional"]
        if op == "any":
            order.reverse()
        state = next((x for x in order if x in states), neutral)
    proofs = set()
    if state == "supported":
        routes = [c["proofs"] for c in children]
        choices = product(*routes) if op == "all" else ((p,) for group in routes for p in group)
        for parts in choices:
            premises = set().union(*parts)
            budget(1 + len(premises))
            proofs.add(tuple(sorted(premises)))
    return dict(op=op, state=state, proofs=[list(p) for p in sorted(proofs)], because=children)


class Relations:
    """Evaluate only explicit targets and imports. Never join through a missing value."""

    def __init__(self, evidence, model, libraries, *, exclude=(), reached=None):
        self.accounts = reached
        fields(model, "format target checks", ["challenges", "report_scopes", "origins", "complete"])
        require(model["format"] == 1, "unknown model")
        self.left = 30000
        self.target = text(model["target"])
        self.rules, self.atoms = {}, {}
        for lib in libraries:
            fields(lib, "format definitions atoms")
            require(lib["format"] == 1, "unknown library")
            for name, meaning in index(lib["atoms"], True).items():
                require(self.atoms.setdefault(name, text(meaning)) == meaning, "competing atom meanings")
            for name, rule in index(lib["definitions"], True).items():
                fields(rule, "author why slots test")
                text(rule["author"])
                text(rule["why"])
                identifiers(rule["slots"])
                require(name not in self.rules, f"competing definition {name}")
                self.rules[name] = rule
        require(self.rules, "no definitions")
        fields(evidence, "scope through inventory sources records",
               ["gaps", "attributes", "complete", "notes", "arrivals"])
        inventory({k: v for k, v in evidence.items()
                   if k in ("scope", "through", "inventory", "sources", "records", "gaps")}, self.atoms)
        self.data = evidence
        require(len(self.rules) <= 256 and len(evidence["inventory"]) <= 256, "split the domain")
        self.domain = sorted(k for k, t in evidence["inventory"].items() if t == self.target)
        require(set(exclude) <= set(self.domain), "unknown removed observation")
        self.domain = [k for k in self.domain if k not in exclude]
        for key, attrs in index(evidence.get("attributes", {}), True).items():
            require(key in evidence["records"], "identity without record")
            names(attrs)
        for key, arrival in index(evidence.get("arrivals", {}), True).items():
            require(key in evidence["sources"], "unknown source")
            text(arrival)
        for note in sequence(evidence.get("notes", [])):
            text(note)
        require("complete" not in model or "complete" not in evidence, "competing domains")
        complete = model.get("complete", evidence.get("complete", {}))
        for target, coverage in index(complete, True).items():
            fields(coverage, "members why")
            text(coverage["why"])
            expected = {k for k, t in evidence["inventory"].items() if t == target}
            require(expected == set(identifiers(coverage["members"])), "coverage membership changed")
        self.closed = self.target in complete
        self.coverage = digest([evidence["scope"], self.target, self.domain, complete.get(self.target)])
        self.challenges = sequence(model.get("challenges", []))
        require(len(self.challenges) <= 100, "too many challenges")
        for issue in self.challenges:
            fields(issue, "atom reason", ["observation", "source", "unknown"])
            require(issue["atom"] in self.atoms, "unmapped objection")
            text(issue["reason"])
            keys = set(issue) - {"atom", "reason"}
            require(keys in ({"observation"}, {"source"}, {"unknown"}), "specify objection scope")
            if "unknown" in issue:
                require(issue["unknown"] is True, "explicit unknown scope required")
            else:
                key = next(iter(keys))
                values = evidence["inventory"] if key == "observation" else evidence["sources"]
                require(issue[key] in values, "unknown objection target")
        self.versions = {}
        for name in self.rules:
            self.version(name, set())

    def version(self, name, stack):
        """Pin meaning transitively, even for imports over an empty domain."""
        require(name not in stack, "recursive import")
        if name not in self.versions:
            rule = self.rules[name]
            imports = {}
            self.validate(rule["test"], set(rule["slots"]), stack | {name}, imports)
            self.versions[name] = digest([rule, imports])
        return self.versions[name]

    def spend(self, n=1):
        self.left -= n
        require(self.left >= 0, "incomplete derivation, reduce the domain or split the question")

    def validate(self, expr, bound, stack, imports):
        self.spend()
        require(sequence(expr), "empty operation")
        op, *args = expr
        if op in ("all", "any"):
            require(args, "empty conjunction or alternative")
            for child in args:
                self.validate(child, bound, stack, imports)
        elif op == "some":
            var, child = args
            require(text(var) not in bound, "shadowed variable")
            self.validate(child, bound | {var}, stack, imports)
        elif op == "use":
            name, *variables = args
            require(all(v in bound for v in variables), "unbound import")
            if text(name) in self.rules:
                rule = self.rules[name]
                require(len(rule["slots"]) == len(variables), "wrong relation arity")
                imports["use " + name] = self.version(name, stack)
        elif op in ("has", "witnesses"):
            if op == "witnesses":
                require(self.accounts is not None, "witness tests need a checked accounts declaration")
                var, literal, spec = args
                accounts.requirement(spec)
            else:
                var, literal = args
            atom = text(literal).removeprefix("!")
            require(var in bound and atom in self.atoms, "unknown predicate")
            imports["has " + atom] = self.atoms[atom]
        else:
            require(op in ("same", "before", "distinct", "is"), "unknown operation")
            n = {"same": 3, "before": 3, "distinct": 2, "is": 2}[op]
            require(len(args) == n and args[0] in bound and text(args[-1]), "invalid selection")
            require(op == "is" or args[1] in bound, "unbound join")

    def fact(self, key, literal):
        atom = literal.removeprefix("!")
        row = self.data["records"].get(key, {})
        claims = row.get("claims", {})
        yes = sorted(s for s, values in claims.items() if literal in values)
        opposite = atom if literal != atom else "!" + atom
        no = sorted(s for s, values in claims.items() if opposite in values)
        issues = [c for c in self.challenges if c["atom"] == atom and (
            c.get("observation") == key or c.get("source") in yes + no or c.get("unknown"))]
        objection = row.get("objections", {}).get(atom)
        if objection:
            issues.append(dict(observation=key, atom=atom, reason=objection))
        if yes and no:
            state = "conflict"
        elif any(c.get("unknown") for c in issues):
            state = "applicability"
        elif yes:
            state = "conditional" if issues else "supported"
        elif no and not issues:
            state = "excluded"
        else:
            state = "unknown"
        reason = self.data.get("gaps", {}).get(key) or row.get("unknown", {}).get(atom)
        self.spend(len(yes) + len(no) + len(issues) + sum(len(q["reason"]) // 100 for q in issues))
        return leaf(state, f"{key} {literal}", observation=key, literal=literal, supporting=yes,
                    opposing=no, challenges=issues, gap=reason)

    def rule(self, name, *values):
        self.spend()
        if name not in self.rules:
            return leaf("untranslated", "", missing=text(name))
        rule = self.rules[name]
        require(len(rule["slots"]) == len(values), "wrong rule arity")
        result = self.evaluate(rule["test"], dict(zip(rule["slots"], values)))
        return dict(rule=name, version=self.versions[name], state=result["state"],
                    proofs=result["proofs"], because=[result])

    def evaluate(self, expr, env):
        self.spend()
        op, *args = expr
        if op == "use":
            return self.rule(args[0], *(env[x] for x in args[1:]))
        if op in ("all", "any"):
            return combine(op, [self.evaluate(e, env) for e in args], self.spend)
        if op == "some":
            var, child = args
            rows = [dict(self.evaluate(child, {**env, var: key}), binding={var: key})
                    for key in self.domain]
            if not self.closed:
                rows.append(leaf("unknown", "", gap="open domain"))
            return combine("any", rows, self.spend)
        key = env[args[0]]
        if op == "witnesses":
            literal, spec = args[1:]
            fact = self.fact(key, literal)
            rows = accounts.trials(self.accounts, key, literal, spec, fact, self.spend)
            result = combine("any", rows, self.spend)
            return dict(result, observation=key, literal=literal, requirement=spec, assertion=fact)
        if op == "has":
            return self.fact(key, args[1])
        if op == "is":
            ok = key == args[1]
            return leaf("supported" if ok else "excluded", f"{key} is", selected=args[1], observation=key)
        other = env[args[1]]
        values = [key, other]
        if op in ("same", "before"):
            values = [self.data.get("attributes", {}).get(k, {}).get(args[2]) for k in values]
        state = "supported" if (values[0] == values[1]) == (op == "same") else "excluded"
        if None in values:
            state = "unknown"
        elif op == "before":
            require(all(re.fullmatch("[0-9]{1,20}", n) for n in values), "expected numeric positions")
            state = "supported" if int(values[0]) < int(values[1]) else "excluded"
        return leaf(state, f"{key} {op} {other} " + digest(values + args[2:]), join=op,
                    observations=[key, other], field=args[2:], values=values)
